# Backend Setup Guide

This guide will help you set up the Cognitiva backend from scratch.

## Prerequisites

### Required

- **Python 3.11+**: The backend requires Python 3.11 or higher
- **uv**: Fast Python package manager ([installation guide](https://github.com/astral-sh/uv))

### Optional

- **WeasyPrint dependencies**: For PDF generation support
- **LLM API keys**: For OpenAI, Groq, or Ollama

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/cognitiva.git
cd cognitiva/backend
```

### 2. Install uv (if not installed)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Install Dependencies

```bash
# Sync all dependencies
uv sync

# This creates a virtual environment and installs all packages
```

### 4. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your configuration
nano .env  # or use your favorite editor
```

#### Environment Variables Reference

```bash
# === LLM Provider Configuration ===
# Choose: openai, groq, or ollama
LLM_PROVIDER=openai
LLM_TEMPERATURE=0.2

# === OpenAI Configuration (if LLM_PROVIDER=openai) ===
OPENAI_API_KEY=sk-proj-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1  # Optional custom endpoint

# === Groq Configuration (if LLM_PROVIDER=groq) ===
GROQ_API_KEY=gsk_your-key-here
GROQ_MODEL=llama-3.3-70b-versatile

# === Ollama Configuration (if LLM_PROVIDER=ollama) ===
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# === Email Configuration (Optional) ===
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### 5. Install PDF Dependencies (Optional)

For PDF generation support, install WeasyPrint system dependencies:

=== "Ubuntu/Debian"
`bash
    sudo apt-get install python3-dev python3-pip python3-setuptools \
        python3-wheel python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 \
        libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
    `

=== "macOS"
`bash
    brew install python3 cairo pango gdk-pixbuf libffi
    `

=== "Windows"
Download and install GTK3 from [https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer)

## Running the Application

### Development Server

```bash
# Start the development server with auto-reload
uv run rr dev

# Or directly with uvicorn
uv run uvicorn cognitiva.app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:

- **API**: [http://localhost:8000](http://localhost:8000)
- **Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=cognitiva --cov-report=html

# Run specific test file
uv run pytest tests/cognitiva/services/langgraph/test_nodes.py

# Run with verbose output
uv run pytest -v
```

### Running the Demo

```bash
# Run the LangGraph research demo
uv run demo

# Or manually
uv run python -m cognitiva.services.langgraph.graph
```

## Verification

### 1. Check API Health

```bash
curl http://localhost:8000/
# Should return: {"message":"Cognitiva API"}
```

### 2. Test Message Endpoint

```bash
curl -X POST http://localhost:8000/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the best practices for Python testing?",
    "context": {
      "max_sources": 3,
      "publish": false
    }
  }'
```

### 3. Check Interactive Docs

Visit [http://localhost:8000/docs](http://localhost:8000/docs) to explore the API interactively.

## Troubleshooting

### Issue: Missing Module Error

```python
ModuleNotFoundError: No module named 'cognitiva'
```

**Solution**: Ensure you're running commands with `uv run`:

```bash
uv run pytest  # ✓ Correct
pytest         # ✗ May not use virtual environment
```

### Issue: API Key Errors

```
RuntimeError: Missing OPENAI_API_KEY for OpenAI provider
```

**Solution**: Check your `.env` file:

1. Ensure the file exists in `backend/` directory
2. Verify the API key is set correctly
3. Restart the server to load new environment variables

### Issue: PDF Generation Fails

```
OSError: cannot load library 'gobject-2.0-0'
```

**Solution**: Install WeasyPrint system dependencies (see step 5 above)

### Issue: Port Already in Use

```
ERROR: [Errno 48] Address already in use
```

**Solution**: Use a different port or kill the existing process:

```bash
# Find process using port 8000
lsof -ti:8000

# Kill the process
kill -9 $(lsof -ti:8000)

# Or use a different port
uv run uvicorn cognitiva.app.main:app --port 8001
```

## Project Commands

The project uses custom commands defined in `pyproject.toml`:

```bash
# Development server
uv run rr dev

# Run tests
uv run rr test

# Run demo
uv run demo
```

## Next Steps

- [Architecture Overview](architecture.md) - Understand the system design
- [API Reference](api.md) - Explore available endpoints
- [Testing Guide](testing.md) - Learn about the test suite
- [LangGraph Service](services/langgraph.md) - Deep dive into workflows
