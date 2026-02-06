# Backend Architecture

This document provides a comprehensive overview of the Cognitiva backend architecture.

## System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Next.js UI]
    end

    subgraph "API Layer"
        API[FastAPI Application]
        MW[Middleware]
        CORS[CORS Handler]
    end

    subgraph "Service Layer"
        LG[LangGraph Service]
        PUB[Publish Service]
        EMAIL[Email Service]
    end

    subgraph "LangGraph Workflow"
        PREP[Prepare Node]
        RES[Research Node]
        DRAFT[Draft Node]
        FPUB[Publish Node]
        FINAL[Final Node]
    end

    subgraph "External Services"
        SEARCH[Web Search]
        LLM[LLM API]
        FS[File System]
        SMTP[SMTP Server]
    end

    UI -->|HTTP| API
    API --> MW
    MW --> CORS
    API --> LG
    API --> PUB
    API --> EMAIL

    LG --> PREP
    PREP --> RES
    RES --> DRAFT
    DRAFT --> FPUB
    FPUB --> FINAL

    RES --> SEARCH
    DRAFT --> LLM
    FPUB --> PUB
    PUB --> FS
    EMAIL --> SMTP
```

## Architectural Layers

### 1. API Layer

The API layer handles HTTP communication and request validation.

**Key Components:**

- **FastAPI Application** (`app/main.py`): Main application instance
- **Request Schemas** (`schemas/requests.py`): Pydantic models
- **Dependency Injection**: Service factory functions

**Responsibilities:**

- Route HTTP requests to appropriate handlers
- Validate incoming data using Pydantic
- Inject dependencies into route handlers
- Handle errors and return appropriate responses
- Provide CORS support for frontend

**Example:**

```python
@app.post("/message")
async def handle_message_endpoint(
    request: MessageRequest,
    handler: Callable = Depends(get_message_handler),
):
    result = handler(request.message, request.context)
    return {"response": result}
```

### 2. Service Layer

The service layer contains business logic and external integrations.

#### LangGraph Service

Orchestrates the research workflow using a state-based graph.

**Components:**

- `graph.py`: Graph construction and execution
- `nodes.py`: Individual node functions
- `states.py`: State type definitions
- `tools.py`: Utility functions (web search, LLM calls)

**Workflow:**

```mermaid
stateDiagram-v2
    [*] --> Prepare
    Prepare --> Research: Validated
    Research --> Draft: Sources Found
    Draft --> Publish: Report Generated
    Publish --> Final: Content Saved
    Final --> [*]
```

#### Publish Service

Handles content generation and file management.

**Responsibilities:**

- Generate markdown files
- Convert markdown to PDF
- Manage output directory
- Return file metadata

**Example:**

```python
def publish_content(title: str, content: str, format: str) -> dict:
    if format == "pdf":
        return _publish_pdf(title, content)
    return _publish_markdown(title, content)
```

#### Email Service

Manages email delivery with attachments.

**Responsibilities:**

- Configure SMTP connection
- Create multipart messages
- Attach files
- Send emails with error handling

### 3. Data Layer

#### State Management

LangGraph uses typed dictionaries for state:

```python
class ResearchState(TypedDict, total=False):
    # Required fields
    message: str
    context: Dict[str, Any]
    query: str

    # Optional fields
    sources: List[Dict[str, str]]
    markdown: str
    publish_path: str
    final_output: str
```

#### Request/Response Models

Pydantic models ensure type safety:

```python
class MessageRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None

class PublishRequest(BaseModel):
    title: str
    content: str
    format: Literal["markdown", "pdf"]
    email: Optional[str] = None
```

## Design Patterns

### 1. Dependency Injection

Services support dependency injection for testability:

```python
def build_graph(chat_model: Optional[BaseChatModel] = None):
    """Graph can use injected or default chat model"""
    if chat_model is None:
        chat_model = create_chat_model()
    return graph.compile()

def handle_message(message: str, context: dict, graph=None):
    """Handler can use injected or default graph"""
    target_graph = graph if graph is not None else _GRAPH
    return target_graph.invoke(state)
```

### 2. Factory Pattern

Chat model creation uses factory pattern:

```python
def create_chat_model() -> BaseChatModel:
    provider = os.getenv("LLM_PROVIDER", "openai")

    if provider == "openai":
        return ChatOpenAI(...)
    elif provider == "groq":
        return ChatGroq(...)
    elif provider == "ollama":
        return ChatOllama(...)
```

### 3. State Machine Pattern

LangGraph implements state machine for workflows:

```python
graph = StateGraph(ResearchState)
graph.add_node("prepare", prepare_state)
graph.add_node("research", research_node)
graph.add_edge("prepare", "research")
graph.set_entry_point("prepare")
```

### 4. Strategy Pattern

Different LLM providers through common interface:

```python
# All implement BaseChatModel interface
model = ChatOpenAI(...)  # or ChatGroq(...) or ChatOllama(...)
response = model.invoke(messages)  # Common interface
```

## Data Flow

### Research Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant LangGraph
    participant Research
    participant LLM
    participant Publish

    Client->>API: POST /message
    API->>API: Validate Request
    API->>LangGraph: handle_message()
    LangGraph->>Research: research_node()
    Research->>Research: web_search()
    Research->>Research: web_fetch()
    Research->>LangGraph: Update state
    LangGraph->>LLM: draft_node()
    LLM->>LLM: Generate report
    LLM->>LangGraph: Update markdown
    LangGraph->>Publish: publish_node()
    Publish->>Publish: Save file
    Publish->>LangGraph: Update path
    LangGraph->>API: Final output
    API->>Client: JSON response
```

### Publish Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Publish
    participant Email
    participant FS as File System
    participant SMTP

    Client->>API: POST /publish
    API->>API: Validate Request
    API->>Publish: publish_content()
    Publish->>FS: Write file
    FS->>Publish: File path
    Publish->>API: Success response

    alt Email requested
        API->>Email: send_email()
        Email->>FS: Read attachment
        Email->>SMTP: Send message
        SMTP->>Email: Delivery status
    end

    API->>Client: JSON response
```

## Error Handling

### Layered Error Handling

```python
# API Layer - HTTP errors
@app.post("/message")
async def handle_message_endpoint(request: MessageRequest):
    try:
        result = handler(request.message, request.context)
        return {"response": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Service Layer - Business logic errors
def research_node(state: ResearchState):
    try:
        results = web_search(query)
    except Exception as exc:
        state["sources"] = [{
            "title": "Search error",
            "snippet": f"Search failed: {exc}"
        }]
    return state

# Infrastructure Layer - External service errors
def web_search(query: str):
    try:
        response = client.get(url)
        response.raise_for_status()
    except httpx.HTTPError as e:
        raise  # Propagate to caller
```

## Security Considerations

### 1. Input Validation

- All inputs validated with Pydantic
- Type checking at runtime
- SQL injection prevention (no direct DB access)

### 2. API Key Management

- Keys stored in environment variables
- Never committed to version control
- Loaded at runtime from `.env` file

### 3. CORS Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. Email Security

- SMTP over TLS (port 587)
- App-specific passwords recommended
- Email validation before sending

## Performance Optimizations

### 1. Module-Level Caching

```python
# Graph built once at module import
_GRAPH = build_graph()

# Reused for all requests
def handle_message(message: str, context: dict):
    return _GRAPH.invoke(state)
```

### 2. Connection Pooling

```python
# httpx Client reuses connections
with httpx.Client(timeout=15.0) as client:
    response = client.get(url)
```

### 3. Async Operations

```python
# FastAPI runs asynchronously
@app.post("/message")
async def handle_message_endpoint(request: MessageRequest):
    # Can handle multiple requests concurrently
    pass
```

### 4. Efficient State Updates

```python
# In-place state updates in LangGraph
def research_node(state: ResearchState):
    state["sources"] = results  # Direct update
    return state
```

## Scalability Considerations

### Horizontal Scaling

- Stateless API design allows multiple instances
- LangGraph state isolated per request
- No session management required

### Vertical Scaling

- Async I/O maximizes single-instance throughput
- Efficient memory usage with generators
- Lazy loading of resources

### Future Enhancements

- Add caching layer (Redis) for repeated queries
- Implement rate limiting for API protection
- Add database for persistent storage
- Queue system for long-running tasks

## Next Steps

- [API Reference](api.md) - Detailed endpoint documentation
- [LangGraph Service](services/langgraph.md) - Workflow deep dive
- [Testing Guide](testing.md) - Test architecture and practices
