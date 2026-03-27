FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Environment defaults (can override via CLI or docker run)
ENV PYTHONUNBUFFERED=1
ENV MODE=full
ENV THRESHOLD=70

# Run app
CMD ["python", "src/monitor.py"]