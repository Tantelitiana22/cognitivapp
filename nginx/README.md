# Nginx Reverse Proxy Configuration

This directory contains the nginx reverse proxy configuration for Cognitiva.

## Files

- `Dockerfile` - nginx Docker image configuration
- `nginx.conf` - Main nginx configuration file
- `.dockerignore` - Files to exclude from Docker build

## Routing Configuration

The nginx reverse proxy provides a single entry point (port 80) for both frontend and backend services:

### Request Routing

| Request Path      | Destination   | Rewrite    | Description               |
| ----------------- | ------------- | ---------- | ------------------------- |
| `/`               | frontend:3000 | None       | Next.js application root  |
| `/api/message`    | backend:8000  | `/message` | Research request endpoint |
| `/api/publish`    | backend:8000  | `/publish` | Publish content endpoint  |
| `/api/health`     | backend:8000  | `/`        | Health check endpoint     |
| `/docs`           | backend:8000  | None       | Swagger UI documentation  |
| `/redoc`          | backend:8000  | None       | ReDoc documentation       |
| `/openapi.json`   | backend:8000  | None       | OpenAPI schema            |
| `/_next/static/*` | frontend:3000 | None       | Next.js static assets     |

### Configuration Features

#### Security Headers

```nginx
X-Frame-Options: SAMEORIGIN
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
```

#### Request Limits

- Max body size: 20MB
- Buffer sizes optimized for large requests

#### Timeouts

- Read timeout: 300s (for long-running LLM requests)
- Connect timeout: 75s

#### WebSocket Support

- Enabled for Next.js HMR (Hot Module Replacement)
- HTTP/1.1 upgrade support

## Customization

### Adding SSL/TLS

Edit `nginx.conf`:

```nginx
server {
    listen 443 ssl http2;
    server_name localhost;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;

    # ... rest of configuration
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    return 301 https://$host$request_uri;
}
```

Mount SSL certificates in `docker-compose.yml`:

```yaml
nginx:
  volumes:
    - ./ssl:/etc/nginx/ssl:ro
```

### Custom Domain

Replace `localhost` with your domain:

```nginx
server {
    listen 80;
    server_name cognitiva.yourdomain.com;
    # ...
}
```

### Rate Limiting

Add before the `server` block:

```nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=frontend_limit:10m rate=30r/s;
```

In location blocks:

```nginx
location /api/ {
    limit_req zone=api_limit burst=20 nodelay;
    # ...
}
```

### CORS Headers

Add to `/api/` location:

```nginx
location /api/ {
    # Handle preflight
    if ($request_method = OPTIONS) {
        add_header Access-Control-Allow-Origin "*";
        add_header Access-Control-Allow-Methods "GET, POST, OPTIONS";
        add_header Access-Control-Allow-Headers "Content-Type, Authorization";
        return 204;
    }

    add_header Access-Control-Allow-Origin "*" always;
    # ...
}
```

### Logging

Add custom log formats:

```nginx
http {
    log_format json_combined escape=json
    '{'
        '"time_local":"$time_local",'
        '"remote_addr":"$remote_addr",'
        '"request":"$request",'
        '"status": $status,'
        '"body_bytes_sent":$body_bytes_sent,'
        '"request_time":$request_time,'
        '"upstream_response_time":"$upstream_response_time"'
    '}';

    access_log /var/log/nginx/access.log json_combined;
}
```

## Testing Configuration

Test nginx configuration syntax:

```bash
docker compose exec nginx nginx -t
```

Reload configuration without downtime:

```bash
docker compose exec nginx nginx -s reload
```

## Rebuilding After Changes

After modifying configuration files:

```bash
# Rebuild nginx service
docker compose build nginx

# Restart with new configuration
docker compose up -d nginx

# Verify it's working
curl -I http://localhost/
```

## Monitoring

### Check nginx status

```bash
docker compose ps nginx
```

### View nginx logs

```bash
# All logs
docker compose logs nginx

# Follow logs
docker compose logs -f nginx

# Last 100 lines
docker compose logs --tail=100 nginx
```

### Access nginx container

```bash
docker compose exec nginx sh
```

Inside container:

```bash
# Check running processes
ps aux

# Check listening ports
netstat -tuln

# Test config
nginx -t

# View error log
tail -f /var/log/nginx/error.log
```

## Troubleshooting

### 502 Bad Gateway

**Cause:** Backend or frontend service is down

**Solution:**

```bash
# Check service status
docker compose ps

# Check service logs
docker compose logs backend
docker compose logs frontend

# Restart services
docker compose restart backend frontend
```

### 504 Gateway Timeout

**Cause:** Request taking too long

**Solution:** Increase timeouts in `nginx.conf`:

```nginx
proxy_read_timeout 600s;  # Increase to 10 minutes
proxy_connect_timeout 120s;
```

### Static Files Not Loading

**Cause:** Caching or routing issue

**Solution:**

```bash
# Clear browser cache
# Or add cache busting headers in nginx.conf

# Check frontend logs
docker compose logs frontend
```

### Configuration Syntax Error

**Cause:** Invalid nginx config

**Solution:**

```bash
# Test configuration
docker compose exec nginx nginx -t

# View error details
docker compose logs nginx
```

## Performance Tuning

### Connection Pooling

```nginx
upstream backend {
    server backend:8000;
    keepalive 32;  # Keep 32 connections open
}

upstream frontend {
    server frontend:3000;
    keepalive 32;
}
```

### Caching

```nginx
# Define cache path
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=1g;

location /api/ {
    proxy_cache api_cache;
    proxy_cache_valid 200 5m;
    proxy_cache_key "$scheme$request_method$host$request_uri";
    # ...
}
```

### Compression

```nginx
http {
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript
               application/json application/javascript application/xml+rss;
}
```

## References

- [Nginx Documentation](https://nginx.org/en/docs/)
- [Nginx Reverse Proxy Guide](https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/)
- [Docker Nginx Image](https://hub.docker.com/_/nginx)
