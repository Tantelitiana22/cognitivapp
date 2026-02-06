# Cognitiva Documentation

Welcome to the Cognitiva documentation! Cognitiva is an AI-powered research and publishing platform that combines **LangGraph** for workflow orchestration with a modern **Next.js** frontend.

## What is Cognitiva?

Cognitiva is a powerful system that:

- 🔍 **Researches** topics using web search and AI analysis
- 📝 **Generates** comprehensive reports in markdown or PDF format
- 📧 **Delivers** content via email with attachments
- 🤖 **Orchestrates** complex workflows using LangGraph
- 🔌 **Integrates** with multiple LLM providers (OpenAI, Groq, Ollama)

## Quick Start

### Backend Setup

```bash
cd backend
uv sync
cp .env.example .env
# Edit .env with your API keys
uv run rr dev
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000) to access the application.

## Architecture Overview

```mermaid
graph LR
    A[User] --> B[Next.js Frontend]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Service]
    D --> E[Research Nodes]
    D --> F[Draft Nodes]
    D --> G[Publish Nodes]
    C --> H[Email Service]
    C --> I[Publish Service]
    E --> J[Web Search]
    F --> K[LLM Provider]
```

## Key Features

### 1. Research Workflow

Automated research pipeline that searches the web, fetches content, and synthesizes information using AI.

### 2. Multiple LLM Support

Choose from OpenAI, Groq, or Ollama models with simple environment configuration.

### 3. Flexible Publishing

Generate outputs in markdown or PDF format with optional email delivery.

### 4. Dependency Injection

Clean, testable architecture with full dependency injection support.

### 5. Comprehensive Testing

51+ unit tests with Given-When-Then pattern for clarity and maintainability.

## Technology Stack

### Backend

- **FastAPI**: Modern Python web framework
- **LangGraph**: Workflow orchestration
- **LangChain**: LLM integration
- **Pydantic**: Data validation
- **httpx**: HTTP client
- **WeasyPrint**: PDF generation

### Frontend

- **Next.js 14**: React framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling

### Development

- **uv**: Fast Python package manager
- **pytest**: Testing framework
- **MkDocs**: Documentation

## Project Structure

```
cognitiva/
├── backend/
│   ├── src/cognitiva/
│   │   ├── app/          # FastAPI application
│   │   ├── schemas/      # Pydantic models
│   │   ├── services/     # Business logic
│   │   │   └── langgraph/  # LangGraph workflows
│   │   └── utils/        # Utilities
│   └── tests/           # Unit tests
├── frontend/
│   └── app/             # Next.js pages
└── docs/                # Documentation
```

## Next Steps

- [Backend Setup Guide](backend/setup.md) - Get the backend running
- [Architecture Overview](backend/architecture.md) - Understand the system design
- [API Reference](backend/api.md) - Explore the API endpoints
- [Testing Guide](backend/testing.md) - Learn about testing practices

## Support

For issues, questions, or contributions, please visit our [GitHub repository](https://github.com/yourusername/cognitiva).
