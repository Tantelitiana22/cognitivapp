# LangGraph Service

The LangGraph service is the heart of Cognitiva's research and content generation workflow. It orchestrates a multi-step process using LangChain agents and state management.

## Overview

LangGraph implements a stateful workflow that:

1. **Prepares** the research context from user input
2. **Researches** topics by searching and fetching web content
3. **Drafts** comprehensive reports using LLM analysis
4. **Publishes** the final output to files and email

```mermaid
graph LR
    A[User Request] --> B[Prepare State]
    B --> C[Research Node]
    C --> D[Draft Node]
    D --> E[Publish Node]
    E --> F[Final Node]
    F --> G[Return Response]
```

## State Management

### ResearchState

The workflow uses a `TypedDict` to maintain state across nodes:

```python
class ResearchState(TypedDict, total=False):
    # Required fields
    message: str           # User's research question
    context: dict          # Configuration options

    # Optional fields
    query: str             # Normalized search query
    sources: list[dict]    # Fetched web sources
    draft: str             # Generated markdown report
    path: str              # Published file path
    error: str             # Error message if failed
```

**State Transitions:**

```mermaid
stateDiagram-v2
    [*] --> Initialize: User message + context
    Initialize --> Normalize: prepare_state()
    Normalize --> Research: research_node()
    Research --> Draft: draft_node()
    Draft --> Publish: publish_node()
    Publish --> Final: final_node()
    Final --> [*]: Return response

    Research --> Final: error
    Draft --> Final: error
    Publish --> Final: error
```

## Workflow Nodes

### 1. Prepare State Node

**Purpose:** Normalize user input and set defaults.

**Function:** `prepare_state(state: ResearchState) -> ResearchState`

**Process:**

- Extracts context from user message
- Sets default values (title, max_sources, tone, etc.)
- Normalizes the search query
- Validates configuration

**Example State Flow:**

```python
# Input
{
    "message": "Explain GraphQL",
    "context": {}
}

# Output
{
    "message": "Explain GraphQL",
    "context": {
        "query": "graphql web technology overview",
        "title": "Cognitiva IT Brief",
        "max_sources": 3,
        "output_format": "markdown",
        "audience": "technical stakeholders",
        "tone": "clear and pragmatic",
        "publish": True
    },
    "query": "graphql web technology overview"
}
```

**Key Operations:**

- `normalize_context(message, context_dict)` - Expands query with context
- Default value assignment for all optional fields
- Query validation and sanitization

---

### 2. Research Node

**Purpose:** Gather information from web sources.

**Function:** `research_node(state: ResearchState) -> ResearchState`

**Process:**

1. Perform web search with normalized query
2. Fetch content from top results (up to `max_sources`)
3. Strip HTML and extract clean text
4. Store structured source data

**Source Data Structure:**

```python
{
    "url": "https://example.com/article",
    "title": "Understanding GraphQL",
    "snippet": "Brief description...",
    "content": "Full article text..."
}
```

**Error Handling:**

- Network failures → Retry with exponential backoff
- Invalid URLs → Skip and continue with remaining sources
- HTML parsing errors → Fall back to raw text

**Example:**

```python
# State after research_node
{
    "query": "graphql overview",
    "sources": [
        {
            "url": "https://graphql.org/learn/",
            "title": "Introduction to GraphQL",
            "snippet": "GraphQL is a query language...",
            "content": "Full text content here..."
        },
        # ... more sources
    ]
}
```

---

### 3. Draft Node

**Purpose:** Generate comprehensive markdown report.

**Function:** `draft_node(state: ResearchState) -> ResearchState`

**Process:**

1. Create synthesis prompt with sources and context
2. Call LLM to analyze and draft report
3. Format output with title and metadata
4. Validate markdown structure

**LLM Prompt Structure:**

```
You are a technical research assistant.

Research Question: {query}
Target Audience: {audience}
Writing Tone: {tone}

Sources:
1. {source1_title}
   {source1_content}
2. {source2_title}
   {source2_content}
...

Task: Create a comprehensive report that:
- Synthesizes information from all sources
- Uses clear markdown formatting
- Includes sections: Summary, Key Concepts, Examples, Conclusion
- Cites sources appropriately
```

**Output Format:**

```markdown
# Document Title

## Summary

Executive summary of findings...

## Key Concepts

Main points organized thematically...

## Detailed Analysis

In-depth exploration...

## Examples

Practical examples and use cases...

## Conclusion

Key takeaways and recommendations...

---

**Sources:**

- [Source 1](url1)
- [Source 2](url2)
```

**LLM Configuration:**

- Model: GPT-4, Groq Llama, or Ollama (configurable)
- Temperature: 0.3 (balanced creativity and consistency)
- Max tokens: 2000 (sufficient for detailed reports)

---

### 4. Publish Node

**Purpose:** Save content to file and send via email.

**Function:** `publish_node(state: ResearchState) -> ResearchState`

**Process:**

1. Check if publishing is enabled
2. Call publish service with content and format
3. Save file to `outputs/` directory
4. Send email if configured
5. Update state with file path

**File Naming:**

```
{title}_{timestamp}.{format}
# Example: graphql_research_20240115_143022.pdf
```

**Email Integration:**

- Only sends if SMTP is configured
- Attaches generated file (markdown or PDF)
- Uses customizable subject and body

**Example:**

```python
# State after publish_node
{
    "draft": "# GraphQL Guide\n\n...",
    "path": "/home/user/cognitiva/backend/src/outputs/graphql_research.pdf",
    "context": {
        "output_format": "pdf",
        "publish": True
    }
}
```

---

### 5. Final Node

**Purpose:** Format workflow response for API.

**Function:** `final_node(state: ResearchState) -> ResearchState`

**Process:**

- Check for errors in state
- Combine draft and file path info
- Format final message
- Return to API handler

**Response Formats:**

=== "Success with Publish"
`     {
        "response": "# Report Title\n\nContent...\n\n---\nSaved pdf to /path/to/file.pdf"
    }
    `

=== "Success without Publish"
`     {
        "response": "# Report Title\n\nContent..."
    }
    `

=== "Error"
`     {
        "response": "Error during research: {error_message}"
    }
    `

---

## Graph Construction

### Building the Graph

**Function:** `build_graph(chat_model: Optional[BaseChatModel] = None) -> StateGraph`

```python
from langgraph.graph import StateGraph
from cognitiva.services.langgraph.nodes import (
    prepare_state,
    research_node,
    draft_node,
    publish_node,
    final_node
)

def build_graph(chat_model=None):
    graph = StateGraph(ResearchState)

    # Add nodes
    graph.add_node("prepare", prepare_state)
    graph.add_node("research", research_node)
    graph.add_node("draft", draft_node)
    graph.add_node("publish", publish_node)
    graph.add_node("final", final_node)

    # Define edges
    graph.set_entry_point("prepare")
    graph.add_edge("prepare", "research")
    graph.add_edge("research", "draft")
    graph.add_edge("draft", "publish")
    graph.add_edge("publish", "final")
    graph.set_finish_point("final")

    return graph.compile()
```

**Dependency Injection:**

- Accepts optional `chat_model` for testing
- Falls back to `create_chat_model()` in production
- Enables mocking without patching

### Message Handling

**Function:** `handle_message(message: str, context: dict, graph=None) -> str`

```python
async def handle_message(message, context, graph=None):
    """
    Process a user message through the LangGraph workflow.

    Args:
        message: User's research question
        context: Configuration dictionary
        graph: Optional pre-built graph (for testing)

    Returns:
        Final response string
    """
    if graph is None:
        graph = _GRAPH  # Use module-level singleton

    initial_state = {
        "message": message,
        "context": context
    }

    result = await graph.ainvoke(initial_state)
    return result.get("response", "No response generated")
```

**Graph Singleton:**

```python
# Module-level graph instance for performance
_GRAPH = build_graph()
```

## LLM Provider Configuration

### Creating Chat Models

**Function:** `create_chat_model(provider: str) -> BaseChatModel`

**Supported Providers:**

=== "OpenAI (Default)"

````python
from langchain_openai import ChatOpenAI

    model = ChatOpenAI(
        model="gpt-4",
        temperature=0.3,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    ```

    **Requirements:**
    - `OPENAI_API_KEY` environment variable
    - Internet connection
    - OpenAI API credits

=== "Groq"
```python
from langchain_groq import ChatGroq

    model = ChatGroq(
        model="llama3-8b-8192",
        temperature=0.3,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )
    ```

    **Requirements:**
    - `GROQ_API_KEY` environment variable
    - Groq API access

=== "Ollama (Local)"
```python
from langchain_ollama import ChatOllama

    model = ChatOllama(
        model="llama3.2",
        temperature=0.3,
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    )
    ```

    **Requirements:**
    - Ollama server running
    - Model pulled: `ollama pull llama3.2`

### Provider Selection

Set via environment variable:

```bash
LLM_PROVIDER=openai  # or groq, ollama
````

### Call LLM Function

```python
def call_llm(prompt: str, chat_model: Optional[BaseChatModel] = None) -> str:
    """
    Call the LLM with a prompt and return the response.

    Args:
        prompt: The input prompt
        chat_model: Optional injected model (for testing)

    Returns:
        LLM response string
    """
    if chat_model is None:
        chat_model = create_chat_model()

    response = chat_model.invoke(prompt)
    return response.content
```

## Web Tools

### Web Search

**Function:** `web_search(query: str, max_results: int = 3) -> list[dict]`

**Provider:** DuckDuckGo (no API key required)

**Returns:**

```python
[
    {
        "url": "https://example.com",
        "title": "Page Title",
        "snippet": "Description preview..."
    },
    # ... up to max_results
]
```

**Features:**

- No rate limits
- Privacy-focused (no tracking)
- Instant results

### Web Fetch

**Function:** `web_fetch(url: str) -> str`

**Process:**

1. Send GET request with browser-like headers
2. Parse HTML response
3. Extract text content
4. Strip HTML tags and scripts
5. Return clean text

**Headers:**

```python
{
    "User-Agent": "Mozilla/5.0 (compatible; CognitivaBot/1.0)",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9"
}
```

**Error Handling:**

- Timeouts (10s limit)
- HTTP errors (4xx, 5xx)
- Invalid content types
- Encoding issues

### HTML Stripping

**Function:** `strip_html(html: str) -> str`

**Process:**

- Remove `<script>` and `<style>` tags
- Remove HTML comments
- Strip all tags
- Decode HTML entities
- Collapse whitespace
- Trim to reasonable length

## Testing the Workflow

### Running Standalone

```bash
# From backend/ directory
uv run python -m cognitiva.services.langgraph.graph
```

This runs a demo research query and prints the result.

### Unit Testing

See [Testing Guide](../testing.md) for comprehensive test coverage:

- 21 tests for tools (web search, fetch, LLM calls)
- 19 tests for nodes (prepare, research, draft, publish, final)
- 11 tests for graph (build, handle_message)

### Manual Testing

```python
from cognitiva.services.langgraph.graph import handle_message

result = await handle_message(
    message="What is Docker?",
    context={
        "max_sources": 2,
        "output_format": "markdown",
        "publish": False
    }
)

print(result)
```

## Performance Considerations

### Caching

- Graph singleton prevents rebuilding on each request
- Consider caching search results for common queries
- LLM responses can be cached by prompt hash

### Async Operations

- Use `ainvoke()` for non-blocking workflow execution
- Web requests use httpx async client
- Multiple source fetches can be parallelized

### Resource Limits

- Limit `max_sources` to avoid excessive API calls
- Set reasonable timeouts for web requests
- Monitor LLM token usage

## Error Recovery

### Graceful Degradation

- Failed source fetches → Continue with available sources
- LLM timeout → Return partial draft
- Publish failure → Return draft without file

### Error Propagation

```python
try:
    result = research_node(state)
except Exception as e:
    return {**state, "error": f"Research failed: {str(e)}"}
```

Errors are captured in state and handled by `final_node`.

## Configuration Reference

| Variable        | Type | Default                    | Description      |
| --------------- | ---- | -------------------------- | ---------------- |
| `query`         | str  | `message`                  | Search query     |
| `title`         | str  | `"Cognitiva IT Brief"`     | Document title   |
| `max_sources`   | int  | `3`                        | Sources to fetch |
| `output_format` | str  | `"markdown"`               | Output format    |
| `audience`      | str  | `"technical stakeholders"` | Target audience  |
| `tone`          | str  | `"clear and pragmatic"`    | Writing style    |
| `publish`       | bool | `True`                     | Save to file     |

## Next Steps

- [Tools Reference](../api.md) - API endpoint details
- [Testing Guide](../testing.md) - Test the workflow
- [Email Service](email.md) - Configure email delivery
