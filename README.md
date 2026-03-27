# 🚀 Drishti AI Monitor

**AI-Powered Real-Time System Monitoring CLI Tool**

Drishti AI Monitor is a lightweight, intelligent command-line tool that monitors system performance metrics in real time and detects anomalies using Machine Learning. It provides live terminal dashboards, logging, and email alerts for proactive system monitoring.

---

## ✨ Features

* 📊 Real-time CPU, Memory, Disk, and Network monitoring
* 🤖 AI-based anomaly detection (Isolation Forest)
* 🚨 Threshold-based fallback alerting (high reliability)
* 📧 Email alerts with top CPU-consuming processes
* 🖥️ Beautiful live CLI dashboard using Rich
* 📝 CSV logging for historical analysis
* ⚙️ Configurable via CLI, ENV, and config file
* 🐳 Fully Dockerized for easy deployment

---

## How It Works

### 1. Baseline Training

* Collects CPU usage data for ~20 seconds
* Trains an Isolation Forest model

### 2. Monitoring

* Continuously tracks system metrics
* Detects anomalies using:

  * ML model (pattern-based)
  * Threshold fallback (rule-based)

### 3. Alerting

* Triggered when:

  * CPU spike persists (3 cycles), OR
  * Anomaly is detected
* Sends email with top processes

---

## 🛠️ Tech Stack

* Python 3.11
* psutil
* scikit-learn
* rich
* resend (email API)
* Docker

---

## 📁 Project Structure

```
drishti-ai/
│── src/
│   └── monitor.py
│── data/
│   ├── system_metrics.csv
│   └── alerts.log
│── config/
│   └── settings.json
│── requirements.txt
│── Dockerfile
│── .env
│── README.md
```

---

## ⚙️ Environment Setup

Create a `.env` file:

```
RESEND_API_KEY=your_api_key
ALERT_FROM_EMAIL=onboarding@resend.dev
```

---

## ▶️ Run Locally

```
python src/monitor.py --threshold 70 --email your@email.com
```

### Demo Mode

```
python src/monitor.py --mode demo --threshold 50 --email your@email.com
```

---

## 🐳 Docker Usage

### Build Image

```
docker build -t drishti-ai .
```

### Run Container

```
docker run --env-file .env drishti-ai \
--mode demo \
--email your@email.com \
--threshold 50
```

---

## 📊 Example Output

```
🚀 Drishti AI Monitor v1.0
Mode       : FULL
Threshold  : 70% CPU
Alerts     : Enabled

CPU Usage: 45%
Memory   : 68%
Disk     : 72%

Status: System Normal
```

---

## 🚨 Alert Example

```
CPU Spike Detected: 85%

Top Processes:
python (PID 1234) CPU: 60%
chrome (PID 5678) CPU: 25%
```

---

## 🎯 Use Cases

* DevOps monitoring
* Developer system tracking
* Lightweight server monitoring
* Learning AI + system design

---

## 🚀 Future Improvements

* Web dashboard (React + FastAPI)
* Grafana integration
* Multi-metric anomaly detection
* Slack/Discord alerts
* Cloud deployment (AWS/GCP)

---

## 👨‍💻 Author

Praneeth Badanapally

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
