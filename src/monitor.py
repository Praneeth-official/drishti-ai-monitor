import psutil
import time
import numpy as np
from sklearn.ensemble import IsolationForest
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.layout import Layout
from rich.progress import Progress, BarColumn, TextColumn
from rich.text import Text
import csv 
from datetime import datetime
import os
import argparse
import ssl
import json
from dotenv import load_dotenv
import resend

console = Console()

# CLI ARguments

parser = argparse.ArgumentParser(description="Drishti AI Monitor")
parser.add_argument("--mode",choices=["demo","full"],default = os.environ.get("MODE","full"))
parser.add_argument("--threshold",type= int,default = int(os.environ.get("THRESHOLD",70)))
parser.add_argument("--email", type = str,default=os.environ.get("EMAIL"))
args = parser.parse_args()

# ENV Variables
load_dotenv()
RESEND_API_KEY = os.getenv("RESEND_API_KEY")
ALERT_FROM_EMAIL = os.getenv("ALERT_FROM_EMAIL","onboarding@resend.dev")

# Settings
CPU_THRESHOLD = args.threshold
SPIKE_COUNT_THRESHOLD = 3
EMAIL_COOLDOWN = 300

spike_counter = 0
last_email_time = 0

# PATHS
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR,"data")
CONFIG_PATH = os.path.join(BASE_DIR, "config")

os.makedirs(DATA_PATH,exist_ok = True)
os.makedirs(CONFIG_PATH,exist_ok = True)

metrics_file = os.path.join(DATA_PATH,"system_metrics.csv")
log_file = os.path.join(DATA_PATH,'alerts.log')
config_file = os.path.join(CONFIG_PATH, "settings.json")


def greet_application():
    app_name = "Drishti AI Monitor"
    version = "v1.0"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = Text()
    header.append("🚀 ", style="bold yellow")
    header.append(f"{app_name} ", style="bold cyan")
    header.append(f"{version}\n", style="bold green")

    header.append("AI-Powered Real-Time System Monitoring\n", style="italic white")
    header.append("──────────────────────────────────────\n", style="dim")

    header.append(f"Start Time : {now}\n", style="yellow")
    header.append("Mode       : ", style="white")
    header.append(f"{args.mode.upper()}\n", style="bold magenta")

    header.append("Threshold  : ", style="white")
    header.append(f"{args.threshold}% CPU\n", style="bold red")

    if args.email:
        header.append("Alerts     : ", style="white")
        header.append(f"{args.email}\n", style="bold green")
    else:
        header.append("Alerts     : Disabled\n", style="bold red")

    console.print(Panel(header, border_style="bright_blue", expand=True))
def load_config():
    if os.path.exists(config_file):
        with open(config_file,"r") as file:
            return json.load(file)
    return {"email":None}

def save_config(data):
    with open(config_file,"w") as file:
        json.dump(data,file,indent = 4)

config = load_config()

# CLI email override

if args.email:
    config["email"] = args.email
    save_config(config)

email = config.get("email")

# CSV Init
if not os.path.exists(metrics_file):
    with open(metrics_file,"w",newline ="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp","cpu","memory","disk","net_sent_MB",
            "net_recv_MB"])
        
# EMAIL

def send_email_alert(receiver,cpu,processes):
    if not RESEND_API_KEY:
        console.print("[red]Missing  RESEND_API_KEY[/red]")
        return
    try:
        resend.api_key = RESEND_API_KEY
        body = f"CPU Spike Detected:{cpu:.1f}%\n\n Top Processes:\n"
        for p in processes:
            body += f"{p.get('name','N/A')} (PID {p.get('pid','?')}) CPU: {p.get('cpu_percent',0)}%\n"
            # body += f"{p['name']} (PID{p['pid']}) CPU: {p['cpu_percent']}%\n"

        resend.Emails.send({
            "from": f"Drishti AI <{ALERT_FROM_EMAIL}>",
            "to":[receiver],
            "subject": f" CPU Alert {cpu:.1f}%",
            "text":body
        })

        console.print("[green]Email Sent[/green]")

    except Exception as e:
        console.print(f"[red]Email error: {e}[/red]")

# System
def get_metrics():
    cpu = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    net = psutil.net_io_counters()
    net_sent = net.bytes_sent /1024/1024 # MB
    net_recv = net.bytes_recv /1024/1024 #MB
    return cpu,memory,disk, net_sent, net_recv
def get_top_processes():
    processes = []
    for p in psutil.process_iter(['pid','name','cpu_percent']):
        try:
            info = p.info
            if info['cpu_percent'] is not None:
                processes.append(info)
        except:
            pass
    return sorted(processes, key = lambda x: x['cpu_percent'], reverse=True)[:3]

console.print("[cyan]Welcome to Drishti AI Monitoring System[/cyan]")
greet_application()
console.print("[cyan]Collecting Baseline data...[/cyan]")

cpu_history = []

with Progress() as progress:
    task = progress.add_task("[green]Training AI Model...", total =20)

    for _ in range(20):
        cpu = psutil.cpu_percent(interval =1)
        cpu_history.append(cpu)
        progress.update(task,advance=1)

model = IsolationForest(contamination=0.05)
model.fit(np.array(cpu_history).reshape(-1,1))

console.print("[green]Model trained successfully[/green]\n")

# Dashboard
def create_layout(cpu,memory,disk,net_sent,net_recv,alert = False,processes= None):
    layout = Layout()

    # Top metrics table
    table = Table(title = "System Metrics", show_lines= True)
    table.add_column("Metric", justify = "left")
    table.add_column("Value", justify="right")

    table.add_row("CPU Usage (%)", f"{cpu:.1f}")
    table.add_row("Memory Usage (%)", f"{memory:.1f}")
    table.add_row("Disk Usage (%)", f"{disk:.1f}")
    table.add_row("Network Sent (MB)", f"{net_sent:.2f}")    
    table.add_row("Network  Received (MB)", f"{net_recv:.2f}")
    # Alert Email

    if alert and processes:
        alert_text = ""
        for p in processes:
            alert_text += f"{p['name']} -> {p['cpu_percent']}%\n"

        alert_panel = Panel(alert_text,title ="CPU Spike", style="red")
    else:
        alert_panel = Panel("System Normal", title ="Status", style= "green")

    layout.split_column(
        Layout(Panel(table), size=15),
        Layout(alert_panel)
    )

    return layout

# Mode
if args.mode == "demo":
    end_time = time.time() + 60

# Monitor Loop
with Live(console=console,refresh_per_second = 1) as live:
    while True:
        cpu, memory, disk, net_sent, net_recv = get_metrics()
        prediction = model.predict([[cpu]])
        anomaly = prediction == -1
        processes = None
        # Spike Detection Logic
        if anomaly or cpu > CPU_THRESHOLD:    
            spike_counter +=1
        else:
            spike_counter =0

        if spike_counter >= SPIKE_COUNT_THRESHOLD:
            processes = get_top_processes()

            # LOG
            with open(log_file,"a") as f:
                f.write(f"{datetime.now()} CPU Spike {cpu:.1f}%\n")
            # Email
            if email and (time.time() - last_email_time > EMAIL_COOLDOWN):
                send_email_alert(email,cpu,processes)
                last_email_time = time.time()
            spike_counter = 0
        # Save Metrics
        with open(metrics_file,"a",newline="") as file:
            writer = csv.writer(file)
            writer.writerow([datetime.now(),cpu,memory,disk, net_sent,net_recv])
        live.update(create_layout(cpu,memory,disk,net_sent, net_recv, anomaly,processes))

        if args.mode == "demo" and time.time() > end_time:
            console.print("[green]Demo finsihed[/green]")
            break
        time.sleep(1)

        
        

