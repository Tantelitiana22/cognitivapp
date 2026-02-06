FROM python:3.11-slim AS builder

# Set working directory
WORKDIR /app

# Install build dependencies for weasyprint
RUN apt-get update && apt-get install -y \
    gcc \
    libcairo2-dev \
    libpango1.0-dev \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-2.0-dev \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files and source code
COPY pyproject.toml ./
COPY src/ ./src/

# Install package with dependencies
RUN uv pip install --system .

# Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies for PDF generation
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder (includes cognitiva package)
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Create outputs directory
RUN mkdir -p /app/src/outputs

# Create non-root user
RUN useradd -m -u 1000 app && \
    chown -R app:app /app

USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read()"

# Run the application
CMD ["uvicorn", "cognitiva.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
