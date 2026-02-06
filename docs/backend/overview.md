# Backend Overview

The Cognitiva backend is a FastAPI application that orchestrates AI-powered research workflows using LangGraph.

## Core Responsibilities

### 1. API Layer

- Handles HTTP requests from the frontend
- Validates input using Pydantic schemas
- Returns structured JSON responses

### 2. Workflow Orchestration

- Uses LangGraph to manage complex research workflows
- Coordinates between multiple services and nodes
- Maintains state throughout the research process

### 3. Content Generation

- Processes research requests
- Generates comprehensive reports
- Supports multiple output formats (markdown, PDF)

### 4. Integration Services

- Web search and content fetching
- LLM API integration (OpenAI, Groq, Ollama)
- Email delivery with SMTP

## Technology Stack

| Component       | Technology | Purpose                            |
| --------------- | ---------- | ---------------------------------- |
| Web Framework   | FastAPI    | High-performance async API         |
| Package Manager | uv         | Fast dependency management         |
| Workflow Engine | LangGraph  | State-based workflow orchestration |
| LLM Integration | LangChain  | Multi-provider LLM abstraction     |
| Validation      | Pydantic   | Request/response validation        |
| HTTP Client     | httpx      | Async web requests                 |
| PDF Generation  | WeasyPrint | HTML to PDF conversion             |
| Testing         | pytest     | Unit and integration tests         |

## Directory Structure

```
backend/
├── src/cognitiva/
│   ├── __init__.py
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py              # FastAPI application & routes
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── requests.py          # Pydantic request models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── email_service.py     # Email delivery
│   │   ├── publish_service.py   # Content publishing
│   │   ├── langgraph_service.py # LangGraph integration
│   │   └── langgraph/           # LangGraph components
│   │       ├── __init__.py
│   │       ├── graph.py         # Workflow graph
│   │       ├── nodes.py         # Node functions
│   │       ├── states.py        # State definitions
│   │       └── tools.py         # Utility functions
│   └── utils/                   # Utility modules
└── tests/                       # Test suite
    └── cognitiva/
        ├── app/                 # API tests
        └── services/
            └── langgraph/       # LangGraph tests
```

## Key Components

### FastAPI Application

The main application entry point that defines:

- API routes for `/message` and `/publish`
- Dependency injection for services
- CORS middleware configuration
- Error handling

### LangGraph Service

Orchestrates the research workflow through:

- **Prepare Node**: Validates and normalizes input
- **Research Node**: Searches web and fetches content
- **Draft Node**: Generates reports using LLM
- **Publish Node**: Creates output files
- **Final Node**: Aggregates results

### Publish Service

Handles content output:

- Markdown file generation
- PDF conversion with WeasyPrint
- File system management

### Email Service

Manages email delivery:

- SMTP configuration
- HTML/plain text emails
- File attachments
- Error handling

## Environment Configuration

Required environment variables:

```bash
# LLM Provider Configuration
LLM_PROVIDER=openai|groq|ollama
LLM_TEMPERATURE=0.2

# OpenAI (if using)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1  # optional

# Groq (if using)
GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile

# Ollama (if using)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

## Design Principles

### 1. Dependency Injection

All services support dependency injection for testability:

```python
def handle_message(message: str, context: dict, graph=None):
    # graph can be injected for testing
    target_graph = graph if graph is not None else _GRAPH
    return target_graph.invoke(state)
```

### 2. Type Safety

Pydantic models ensure type safety throughout:

```python
class MessageRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None
```

### 3. Error Handling

Graceful error handling at every level:

```python
try:
    results = web_search(query)
except Exception as exc:
    state["sources"] = [{"title": "Search error", ...}]
```

### 4. Testability

51+ unit tests with Given-When-Then pattern:

```python
def test_research_node_success(self, mocker):
    # Given: Mocked dependencies
    mock_web_search = mocker.patch(...)

    # When: Running the node
    result = research_node(state)

    # Then: Verify expected behavior
    assert len(result.get("sources")) == 2
```

## Performance Considerations

- **Async Operations**: FastAPI runs asynchronously for high concurrency
- **HTTP Connection Pooling**: Reuses connections for web requests
- **LLM Caching**: Model instances cached at module level
- **State Management**: Efficient state updates in LangGraph

## Next Steps

- [Setup Guide](setup.md) - Install and configure the backend
- [Architecture Details](architecture.md) - Deep dive into the system design
- [API Reference](api.md) - Complete API documentation
