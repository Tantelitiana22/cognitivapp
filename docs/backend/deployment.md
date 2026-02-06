# Deployment Guide

Guide for deploying Cognitiva backend to production environments.

## Overview

This guide covers deploying the Cognitiva backend using various strategies:

- Docker containerization
- Cloud platform deployment (AWS, GCP, Azure)
- Process management
- Environment configuration
- Monitoring and logging

## Prerequisites

Before deployment:

- ✅ All tests passing (`pytest`)
- ✅ Environment variables configured
- ✅ Database migrations completed (if applicable)
- ✅ API keys and secrets secured
- ✅ Dependencies installed and locked

## Docker Deployment

### Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for PDF generation
RUN apt-get update && apt-get install -y \
    python3-dev \
    python3-pip \
    python3-cffi \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml .
COPY README.md .

# Install Python dependencies
RUN uv pip install --system -e .

# Copy application code
COPY src/ /app/src/

# Create outputs directory
RUN mkdir -p /app/src/outputs

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "cognitiva.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml

```yaml
version: "3.8"

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - LLM_PROVIDER=${LLM_PROVIDER}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GROQ_API_KEY=${GROQ_API_KEY}
      - OLLAMA_BASE_URL=${OLLAMA_BASE_URL}
      - SMTP_HOST=${SMTP_HOST}
      - SMTP_PORT=${SMTP_PORT}
      - SMTP_USERNAME=${SMTP_USERNAME}
      - SMTP_PASSWORD=${SMTP_PASSWORD}
      - SMTP_FROM=${SMTP_FROM}
    volumes:
      - ./backend/src/outputs:/app/src/outputs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    depends_on:
      - backend
    restart: unless-stopped
```

### Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Multi-Stage Build (Optimized)

```dockerfile
# Build stage
FROM python:3.11-slim AS builder

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml README.md ./

# Install dependencies
RUN uv pip install --system -e .

# Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# Copy application
COPY src/ /app/src/

# Create non-root user
RUN useradd -m -u 1000 app && \
    chown -R app:app /app
USER app

EXPOSE 8000

CMD ["uvicorn", "cognitiva.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Cloud Platform Deployment

### AWS Elastic Beanstalk

**1. Install EB CLI:**

```bash
pip install awsebcli
```

**2. Initialize EB:**

```bash
cd backend
eb init -p python-3.11 cognitiva-backend
```

**3. Create environment:**

```bash
eb create cognitiva-prod
```

**4. Deploy:**

```bash
eb deploy
```

**5. Set environment variables:**

```bash
eb setenv \
  LLM_PROVIDER=openai \
  OPENAI_API_KEY=sk-xxx \
  SMTP_HOST=smtp.gmail.com \
  SMTP_PORT=587
```

### AWS ECS (Fargate)

**task-definition.json:**

```json
{
  "family": "cognitiva-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "cognitiva-backend",
      "image": "your-ecr-repo/cognitiva-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "LLM_PROVIDER",
          "value": "openai"
        }
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:openai-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/cognitiva-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run

**1. Build and push image:**

```bash
# Build
docker build -t gcr.io/your-project/cognitiva-backend:latest .

# Push to GCR
docker push gcr.io/your-project/cognitiva-backend:latest
```

**2. Deploy:**

```bash
gcloud run deploy cognitiva-backend \
  --image gcr.io/your-project/cognitiva-backend:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "LLM_PROVIDER=openai" \
  --set-secrets "OPENAI_API_KEY=openai-key:latest"
```

### Azure Container Instances

```bash
az container create \
  --resource-group cognitiva-rg \
  --name cognitiva-backend \
  --image your-acr.azurecr.io/cognitiva-backend:latest \
  --cpu 1 \
  --memory 1 \
  --ports 8000 \
  --environment-variables \
    LLM_PROVIDER=openai \
  --secure-environment-variables \
    OPENAI_API_KEY=$OPENAI_API_KEY
```

## Process Management

### Systemd Service

Create `/etc/systemd/system/cognitiva-backend.service`:

```ini
[Unit]
Description=Cognitiva Backend API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/cognitiva/backend
Environment="PATH=/opt/cognitiva/backend/.venv/bin"
EnvironmentFile=/opt/cognitiva/backend/.env
ExecStart=/opt/cognitiva/backend/.venv/bin/uvicorn cognitiva.app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start:**

```bash
sudo systemctl enable cognitiva-backend
sudo systemctl start cognitiva-backend
sudo systemctl status cognitiva-backend
```

### Supervisor

Install supervisor:

```bash
sudo apt-get install supervisor
```

Create `/etc/supervisor/conf.d/cognitiva-backend.conf`:

```ini
[program:cognitiva-backend]
directory=/opt/cognitiva/backend
command=/opt/cognitiva/backend/.venv/bin/uvicorn cognitiva.app.main:app --host 0.0.0.0 --port 8000
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/supervisor/cognitiva-backend.err.log
stdout_logfile=/var/log/supervisor/cognitiva-backend.out.log
environment=PATH="/opt/cognitiva/backend/.venv/bin",LLM_PROVIDER="openai"
```

**Control:**

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start cognitiva-backend
```

## Reverse Proxy

### Nginx

Create `/etc/nginx/sites-available/cognitiva`:

```nginx
upstream cognitiva_backend {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.cognitiva.example.com;

    # Redirect to HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.cognitiva.example.com;

    # SSL configuration
    ssl_certificate /etc/letsencrypt/live/api.cognitiva.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.cognitiva.example.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Proxy settings
    location / {
        proxy_pass http://cognitiva_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts for long-running requests
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # Static files (if any)
    location /static/ {
        alias /opt/cognitiva/backend/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

**Enable and reload:**

```bash
sudo ln -s /etc/nginx/sites-available/cognitiva /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### SSL with Let's Encrypt

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d api.cognitiva.example.com

# Auto-renewal
sudo certbot renew --dry-run
```

## Environment Configuration

### Production .env

```bash
# Application
APP_ENV=production
DEBUG=false

# LLM Provider
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-prod-xxx

# SMTP
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=SG.xxx
SMTP_FROM=noreply@cognitiva.com

# Security
ALLOWED_HOSTS=api.cognitiva.example.com
CORS_ORIGINS=https://cognitiva.example.com

# Logging
LOG_LEVEL=INFO
```

### Secrets Management

=== "AWS Secrets Manager"

````python
import boto3
import json

    def get_secret(secret_name):
        client = boto3.client('secretsmanager', region_name='us-east-1')
        response = client.get_secret_value(SecretId=secret_name)
        return json.loads(response['SecretString'])

    # Use in app
    secrets = get_secret('cognitiva/prod')
    OPENAI_API_KEY = secrets['OPENAI_API_KEY']
    ```

=== "Google Secret Manager"
```python
from google.cloud import secretmanager

    def get_secret(project_id, secret_id):
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
        response = client.access_secret_version(request={"name": name})
        return response.payload.data.decode('UTF-8')
    ```

=== "Azure Key Vault"
```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

    def get_secret(vault_url, secret_name):
        credential = DefaultAzureCredential()
        client = SecretClient(vault_url=vault_url, credential=credential)
        return client.get_secret(secret_name).value
    ```

## Monitoring & Logging

### Application Logging

Configure structured logging in `main.py`:

```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data)

# Configure logging
logging.basicConfig(level=logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.getLogger().handlers = [handler]
````

### Health Checks

Add health check endpoint:

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }
```

### Metrics with Prometheus

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

# Add instrumentation
Instrumentator().instrument(app).expose(app)

# Metrics available at /metrics
```

### Error Tracking with Sentry

```bash
pip install sentry-sdk
```

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[FastApiIntegration()],
    environment=os.getenv("APP_ENV", "production"),
    traces_sample_rate=0.1,
)
```

## Performance Optimization

### Gunicorn (Multi-worker)

```bash
# Install
pip install gunicorn uvicorn[standard]

# Run with workers
gunicorn cognitiva.app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

**gunicorn.conf.py:**

```python
import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
timeout = 120
keepalive = 5
accesslog = "-"
errorlog = "-"
loglevel = "info"
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_settings():
    return Settings()
```

### Database Connection Pooling

If using database:

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=0
)
```

## Backup & Recovery

### Automated Backups

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/cognitiva"
DATE=$(date +%Y%m%d-%H%M%S)

# Backup outputs directory
tar -czf "$BACKUP_DIR/outputs-$DATE.tar.gz" /opt/cognitiva/backend/src/outputs/

# Cleanup old backups (keep 7 days)
find "$BACKUP_DIR" -name "outputs-*.tar.gz" -mtime +7 -delete
```

**Cron job:**

```cron
0 2 * * * /opt/cognitiva/scripts/backup.sh
```

## Scaling Strategies

### Horizontal Scaling

- Deploy multiple instances behind load balancer
- Use shared storage for outputs (S3, NFS)
- Implement stateless design

### Vertical Scaling

- Increase CPU/memory for workers
- Optimize worker count based on load
- Monitor resource utilization

### Auto-Scaling (AWS)

```yaml
# ECS Service auto-scaling
Type: AWS::ApplicationAutoScaling::ScalableTarget
Properties:
  MaxCapacity: 10
  MinCapacity: 2
  ResourceId: service/cognitiva-cluster/cognitiva-backend
  ScalableDimension: ecs:service:DesiredCount
  ServiceNamespace: ecs
```

## Troubleshooting

### Common Issues

=== "502 Bad Gateway"
**Cause:** Backend not running or unreachable

    **Solution:**
    ```bash
    # Check service status
    sudo systemctl status cognitiva-backend

    # Check logs
    sudo journalctl -u cognitiva-backend -n 100

    # Restart service
    sudo systemctl restart cognitiva-backend
    ```

=== "Slow Response Times"
**Cause:** Insufficient workers or resources

    **Solution:**
    - Increase Gunicorn workers
    - Add more CPU/memory
    - Enable caching
    - Optimize database queries

=== "Memory Leaks"
**Cause:** Unclosed resources or large objects

    **Solution:**
    - Use context managers for file/network operations
    - Limit cache sizes
    - Monitor with memory profiler

## Security Checklist

- [ ] HTTPS enabled with valid certificates
- [ ] API keys stored in secrets manager
- [ ] CORS configured for specific origins
- [ ] Rate limiting implemented
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (if using DB)
- [ ] XSS protection headers
- [ ] Regular dependency updates
- [ ] Security scanning in CI/CD
- [ ] Monitoring and alerting enabled

## Next Steps

- [Architecture](architecture.md) - Understand system design
- [Setup Guide](setup.md) - Local development setup
- [Testing Guide](testing.md) - Verify deployment
- [API Reference](api.md) - Test endpoints
