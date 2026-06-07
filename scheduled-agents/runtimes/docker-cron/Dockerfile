FROM python:3.12-slim

WORKDIR /app

# Install cron
RUN apt-get update && apt-get install -y cron && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent code
COPY agents/ ./agents/

# Copy crontab and entrypoint
COPY runtimes/docker-cron/crontab /etc/cron.d/agent-cron
COPY runtimes/docker-cron/entrypoint.sh /entrypoint.sh

RUN chmod 0644 /etc/cron.d/agent-cron && \
    crontab /etc/cron.d/agent-cron && \
    chmod +x /entrypoint.sh

# Outputs volume
VOLUME ["/app/agents/outputs"]

ENTRYPOINT ["/entrypoint.sh"]
