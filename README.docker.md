# Docker Deployment Guide

This guide covers running Cognitiva using Docker and Docker Compose.

## Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

### Running with Docker Compose

1. **Copy environment file:**

   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your API keys:**

   ```bash
   # Required: Set your LLM provider and API key
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-your-key-here

   # Optional: SMTP for email delivery
   SMTP_HOST=smtp.gmail.com
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   ```

3. **Start the services:**

   ```bash
   docker compose up -d
   ```

4. **Access the application:**
   - Application: http://localhost (all-in-one URL)
   - Frontend: http://localhost/
   - Backend API: http://localhost/api/
   - API Docs: http://localhost/docs
   - ReDoc: http://localhost/redoc

   **Note:** Nginx reverse proxy routes all traffic through port 80:
   - `/` → Frontend (Next.js)
   - `/api/*` → Backend API
   - `/docs`, `/redoc`, `/openapi.json` → API documentation

5. **View logs:**

   ```bash
   docker compose logs -f
   ```

6. **Stop the services:**
   ```bash
   docker compose down
   ```

## Service Configuration

### Nginx Reverse Proxy

- **Port:** 80 (only exposed port)
- **Purpose:** Single entry point for all services
- **Routing:**
  - `/` → Frontend (Next.js)
  - `/api/*` → Backend (rewritten to `/`)
  - `/docs`, `/redoc`, `/openapi.json` → Backend API documentation
- **Health Check:** HTTP GET to `/api/health`

**Architecture:**

```
Client (Browser)
      ↓
   Port 80
      ↓
   Nginx Reverse Proxy
      ├─→ / → Frontend:3000 (Next.js)
      └─→ /api/* → Backend:8000 (FastAPI)
```

### Backend Service

- **Internal Port:** 8000 (not exposed externally)
- **Access:** Via nginx at `/api/*`
- **Health Check:** HTTP GET to `/`
- **Volumes:** `./backend/src/outputs` (persisted outputs)

### Frontend Service

- **Internal Port:** 3000 (not exposed externally)
- **Access:** Via nginx at `/`
- **Depends on:** Backend service
- **Environment:** Production mode
- **API Calls:** Configured to use `/api` (proxied by nginx)

### Ollama Service (Optional)

To use Ollama for local LLM inference:

```bash
# Start with Ollama profile
docker compose --profile ollama up -d

# Pull a model
docker compose exec ollama ollama pull llama3.2

# Update .env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434
```

## Docker Commands

### Build and Run

```bash
# Build images
docker compose build

# Build with no cache
docker compose build --no-cache

# Start services
docker compose up -d

# Start specific service
docker compose up -d backend
```

### Manage Services

```bash
# View running containers
docker compose ps

# View logs
docker compose logs -f

# View logs for specific service
docker compose logs -f backend

# Restart services
docker compose restart

# Stop services
docker compose stop

# Remove containers
docker compose down

# Remove containers and volumes
docker compose down -v
```

### Execute Commands

```bash
# Run command in backend
docker compose exec backend python -m cognitiva.services.langgraph.graph

# Run tests
docker compose exec backend pytest

# Access backend shell
docker compose exec backend bash

# Access frontend shell
docker compose exec frontend sh
```

## Building Individual Images

### Backend

```bash
cd backend
docker build -t cognitiva-backend:latest .
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-xxx \
  cognitiva-backend:latest
```

### Frontend

```bash
cd frontend
docker build -t cognitiva-frontend:latest .
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=/api \
  cognitiva-frontend:latest
```

## Nginx Configuration

### Default Configuration

The nginx reverse proxy is configured in `nginx/nginx.conf` with the following routing:

| Request Path    | Proxied To    | Description                                           |
| --------------- | ------------- | ----------------------------------------------------- |
| `/`             | Frontend:3000 | Next.js application                                   |
| `/api/*`        | Backend:8000  | API endpoints (rewrites `/api/message` to `/message`) |
| `/docs`         | Backend:8000  | Swagger UI documentation                              |
| `/redoc`        | Backend:8000  | ReDoc documentation                                   |
| `/openapi.json` | Backend:8000  | OpenAPI schema                                        |

### Customizing Nginx

Edit `nginx/nginx.conf` to customize:

**SSL/HTTPS Support:**

```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    # ... rest of configuration
}
```

**Custom Domain:**

```nginx
server {
    listen 80;
    server_name cognitiva.yourdomain.com;
    # ... rest of configuration
}
```

**Rate Limiting:**

```nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

location /api/ {
    limit_req zone=api_limit burst=20;
    # ... rest of configuration
}
```

**CORS Headers:**

```nginx
location /api/ {
    add_header Access-Control-Allow-Origin "*" always;
    add_header Access-Control-Allow-Methods "GET, POST, OPTIONS" always;
    # ... rest of configuration
}
```

After modifying nginx config, rebuild:

```bash
docker compose build nginx
docker compose up -d nginx
```

## Production Deployment

### Environment Variables

Set production values in `.env`:

```bash
# Production LLM provider
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-prod-xxx

# Production SMTP
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=SG.xxx
SMTP_FROM=noreply@cognitiva.com
```

### Running in Production

```bash
# Use production compose file
docker compose -f docker-compose.yml up -d

# Monitor logs
docker compose logs -f --tail=100

# Check health
docker compose ps
```

### External Reverse Proxy (Optional)

If you need an external nginx in front of Docker (e.g., for SSL termination or multiple applications):

```nginx
server {
    listen 80;
    server_name cognitiva.example.com;

    # SSL configuration (if needed)
    # listen 443 ssl http2;
    # ssl_certificate /path/to/cert.pem;
    # ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:80;  # Pass to Docker nginx
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Note:** The Docker setup already includes nginx as a reverse proxy. This external configuration is only needed for additional features like:

- SSL/TLS termination
- Multiple applications on the same server
- Advanced load balancing
- CDN integration

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs backend
docker compose logs frontend

# Check health status
docker compose ps
```

### Backend Health Check Failing

```bash
# Test backend manually
curl http://localhost:8000/

# Check environment variables
docker compose exec backend env | grep -E "(LLM|OPENAI|GROQ)"
```

### Frontend Can't Connect to Backend

```bash
# Verify network connection
docker compose exec frontend ping backend

# Check environment variable
docker compose exec frontend env | grep NEXT_PUBLIC_API_URL
```

### Permission Issues with Outputs

```bash
# Fix ownership
sudo chown -R $USER:$USER backend/src/outputs

# Or remove volume and recreate
docker compose down -v
docker compose up -d
```

### Rebuild After Code Changes

```bash
# Rebuild specific service
docker compose build backend
docker compose up -d backend

# Rebuild all services
docker compose build
docker compose up -d
```

## Performance Optimization

### Multi-stage Builds

Both Dockerfiles use multi-stage builds to minimize image size:

- **Backend:** ~200MB (vs ~800MB without multi-stage)
- **Frontend:** ~120MB (vs ~600MB without multi-stage)

### Resource Limits

Add resource limits in `docker-compose.yml`:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: "2"
          memory: 2G
        reservations:
          cpus: "1"
          memory: 1G
```

### Caching

Docker layer caching speeds up builds:

- Dependencies installed before copying source code
- Use `.dockerignore` to exclude unnecessary files

## Security Best Practices

1. **Non-root User:** Both images run as non-root users
2. **Secrets:** Use Docker secrets or environment files (not committed)
3. **Health Checks:** Automatic container restart on failure
4. **Network Isolation:** Services communicate via private network
5. **Volume Permissions:** Proper ownership on mounted volumes

## Next Steps

- [Deployment Guide](docs/backend/deployment.md) - Production deployment
- [API Reference](docs/backend/api.md) - API documentation
- [Architecture](docs/backend/architecture.md) - System design
