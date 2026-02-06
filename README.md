# Cognitiva

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-FF6B6B?style=for-the-badge&logo=graph&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=protocol&logoColor=white)](https://modelcontextprotocol.io/)

[![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)

[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Nginx](https://img.shields.io/badge/Nginx-009639?style=for-the-badge&logo=nginx&logoColor=white)](https://nginx.org/)
[![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://pytest.org/)
[![MkDocs](https://img.shields.io/badge/MkDocs-526CFE?style=for-the-badge&logo=materialformkdocs&logoColor=white)](https://www.mkdocs.org/)

LangGraph + MCP backend with a Next.js frontend for publishing markdown or PDF, with optional email delivery.

## Quick Start with Docker 🐳

The fastest way to get started:

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Edit .env with your API keys
# Set at minimum: OPENAI_API_KEY (or GROQ_API_KEY)

# 3. Start all services
docker compose up -d

# 4. Access the application
# Single URL for everything: http://localhost
# Frontend: http://localhost/
# Backend API: http://localhost/api/
# API Docs: http://localhost/docs
```

See [README.docker.md](README.docker.md) for detailed Docker documentation.

## Architecture

```
┌─────────────────────────────────────────┐
│         Client (Browser)                │
└─────────────────┬───────────────────────┘
                  │
                  │ Port 80
                  ▼
┌─────────────────────────────────────────┐
│      Nginx Reverse Proxy                │
│  - Single entry point                   │
│  - Routes: / → Frontend                 │
│  - Routes: /api/* → Backend             │
└──────────┬──────────────┬───────────────┘
           │              │
           │              │
    ┌──────▼─────┐   ┌───▼────────┐
    │  Frontend  │   │  Backend   │
    │  Next.js   │   │  FastAPI   │
    │  Port 3000 │   │  Port 8000 │
    └────────────┘   └────┬───────┘
                          │
                     ┌────▼─────────┐
                     │  LangGraph   │
                     │  + LLM       │
                     └──────────────┘
```

## Structure

- `backend/` FastAPI service (LangGraph + MCP orchestration)
- `frontend/` Next.js app (message + publish UI)
- `nginx/` Reverse proxy configuration
- `frontend/` Next.js app (message + publish UI)

## Local Development Setup

### Backend setup (uv)

```bash
cd backend
uv sync
cp .env.example .env
uv run rr dev
```

If you want PDF output, install WeasyPrint and its system dependencies.

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Set the API base if the backend is on a different host:

```bash
export NEXT_PUBLIC_API_BASE=http://localhost:8000
```

## Backend tests

```bash
cd backend
uv run rr test
```

## Endpoints

- `POST /message` -> `{ message, context? }`
- `POST /publish` -> `{ title, content, format: 'markdown'|'pdf', email?, email_subject?, email_body? }`

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
docker compose up -d
```

### Building Individual Images

```bash
# Backend
cd backend && docker build -t cognitiva-backend .

# Frontend
cd frontend && docker build -t cognitiva-frontend .
```

See [README.docker.md](README.docker.md) for complete Docker documentation.

## Documentation

Comprehensive documentation is available in the `docs/` directory:

```bash
# View documentation locally
./backend/.venv/bin/mkdocs serve
```

Then visit http://localhost:8000

- **[Setup Guide](docs/backend/setup.md)** - Installation and configuration
- **[API Reference](docs/backend/api.md)** - Complete API documentation
- **[Architecture](docs/backend/architecture.md)** - System design
- **[Testing Guide](docs/backend/testing.md)** - Test suite documentation
- **[Contributing](docs/contributing.md)** - Contribution guidelines

## Notes

- Email delivery uses SMTP env vars in `backend/.env.example`.
- LangGraph + MCP logic is stubbed in `backend/services/langgraph_service.py`.
