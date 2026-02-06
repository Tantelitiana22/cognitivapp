# MCP Integration with LangGraph

This guide shows how to integrate MCP tools with your LangGraph workflows in Cognitiva.

## Quick Integration

The simplest way to use MCP with your existing LangGraph code is to replace tool imports:

```python
# Before
from cognitiva.services.langgraph.tools import web_search, web_fetch

# After (with MCP fallback)
from cognitiva.services.mcp.tools import (
    web_search_mcp as web_search,
    web_fetch_mcp as web_fetch
)

# Everything else stays the same!
```

This provides **automatic fallback** - uses MCP when available, falls back to custom tools otherwise.

## Integration Approaches

### Approach 1: Drop-in Replacement (Recommended)

Replace tool imports in your nodes without changing any other code.

**File:** `backend/src/cognitiva/services/langgraph/nodes.py`

```python
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.mcp.tools import (
    web_search_mcp as web_search,
    web_fetch_mcp as web_fetch
)

def research_node(state: ResearchState) -> ResearchState:
    """Perform web research using MCP tools (with fallback)."""
    query = state["query"]
    max_sources = state["max_sources"]

    sources = []
    try:
        # Uses MCP if available, else custom implementation
        results = web_search(query, max_results=max_sources)

        for result in results:
            snippet = web_fetch(result["url"], max_chars=1000)
            sources.append({
                "title": result["title"],
                "url": result["url"],
                "snippet": snippet,
            })
    except Exception as exc:
        sources = [{"title": "Error", "url": "", "snippet": str(exc)}]

    state["sources"] = sources
    return state
```

**Benefits:**

- ✅ Minimal code changes
- ✅ No breaking changes
- ✅ Automatic fallback
- ✅ Easy to rollback

### Approach 2: Explicit MCP Tools

Access all MCP tools directly in your workflow.

```python
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.mcp import get_mcp_toolkit

async def enhanced_research_node(state: ResearchState) -> ResearchState:
    """Research node with full MCP toolkit access."""
    # Get all available MCP tools
    toolkit = await get_mcp_toolkit()
    tools = toolkit.get_tools()

    # Log available capabilities
    print(f"Using {len(tools)} MCP tools")

    # Use specific tools
    # ... your research logic here

    return state
```

**Benefits:**

- ✅ Access to all MCP server capabilities
- ✅ Dynamic tool discovery
- ✅ Full flexibility

**Tradeoffs:**

- ❌ More complex code
- ❌ Requires async handling
- ❌ Harder to test

### Approach 3: LLM with MCP Tools

Let the LLM decide which tools to use from the full MCP toolkit.

```python
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.mcp.tools import call_llm_with_mcp_tools
from cognitiva.services.langgraph.tools import create_chat_model

async def llm_research_node(state: ResearchState) -> ResearchState:
    """Research node where LLM uses MCP tools autonomously."""
    query = state["query"]

    # LLM has access to all MCP tools
    chat_model = create_chat_model()
    response = await call_llm_with_mcp_tools(
        chat_model=chat_model,
        system_prompt="""You are a research assistant with access to web tools.
        Use the available tools to find relevant information.""",
        user_prompt=f"Research this topic: {query}"
    )

    state["research_summary"] = response
    return state
```

**Benefits:**

- ✅ LLM chooses optimal tools
- ✅ Leverages all MCP capabilities
- ✅ Reduced manual tool orchestration

**Tradeoffs:**

- ❌ Less control over tool usage
- ❌ Potentially higher LLM costs
- ❌ Requires careful prompt engineering

## Example: Full Integration

Here's a complete example showing MCP integration in a LangGraph workflow:

### Step 1: Update Nodes

`backend/src/cognitiva/services/langgraph/nodes.py`:

```python
"""Research workflow nodes with MCP integration."""

from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.mcp.tools import (
    web_search_mcp as web_search,
    web_fetch_mcp as web_fetch
)

def research_node(state: ResearchState) -> ResearchState:
    """Web research with MCP-enhanced tools."""
    query = state.get("query", "")
    max_sources = state.get("max_sources", 5)

    if not query:
        return {**state, "sources": []}

    sources = []
    try:
        search_results = web_search(query, max_results=max_sources)

        for result in search_results:
            try:
                content = web_fetch(result["url"], max_chars=1500)
                sources.append({
                    "title": result["title"],
                    "url": result["url"],
                    "snippet": content,
                })
            except Exception as e:
                print(f"Failed to fetch {result['url']}: {e}")

    except Exception as e:
        print(f"Search failed: {e}")

    return {**state, "sources": sources}

def summarize_node(state: ResearchState) -> ResearchState:
    """Summarize research findings."""
    # ... existing summarization logic
    return state
```

### Step 2: Graph Definition

`backend/src/cognitiva/services/langgraph/graph.py`:

```python
"""LangGraph research workflow with MCP tools."""

from langgraph.graph import StateGraph, END
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.langgraph.nodes import research_node, summarize_node

def build_graph() -> StateGraph:
    """Build research workflow graph (MCP-enabled)."""
    workflow = StateGraph(ResearchState)

    # Add nodes (using MCP-enhanced tools internally)
    workflow.add_node("research", research_node)
    workflow.add_node("summarize", summarize_node)

    # Define edges
    workflow.set_entry_point("research")
    workflow.add_edge("research", "summarize")
    workflow.add_edge("summarize", END)

    return workflow.compile()
```

### Step 3: Use the Graph

```python
from cognitiva.services.langgraph.graph import build_graph

# Build graph (MCP tools automatically used)
graph = build_graph()

# Run research
result = graph.invoke({
    "query": "Latest developments in LangGraph",
    "max_sources": 5,
    "sources": [],
    "summary": "",
})

print(f"Found {len(result['sources'])} sources")
print(f"Summary: {result['summary']}")
```

## Testing MCP Integration

### Unit Tests

Test with MCP server available and unavailable:

```python
import pytest
from cognitiva.services.mcp.tools import web_search_mcp

@pytest.mark.asyncio
async def test_web_search_with_mcp():
    """Test web search when MCP is available."""
    results = web_search_mcp("test query", max_results=3)

    assert len(results) <= 3
    assert all("title" in r for r in results)
    assert all("url" in r for r in results)

@pytest.mark.asyncio
async def test_web_search_fallback():
    """Test fallback when MCP unavailable."""
    # Disable MCP servers in config
    # Test that custom implementation is used
    results = web_search_mcp("test query")

    # Should still work via fallback
    assert isinstance(results, list)
```

### Integration Tests

Test full workflow with MCP:

```python
import pytest
from cognitiva.services.langgraph.graph import build_graph

@pytest.mark.asyncio
async def test_research_workflow_with_mcp():
    """Test full research workflow using MCP tools."""
    graph = build_graph()

    result = graph.invoke({
        "query": "Python async programming",
        "max_sources": 3,
        "sources": [],
        "summary": "",
    })

    # Verify research completed
    assert len(result["sources"]) > 0
    assert result["summary"] != ""

    # Verify source structure
    for source in result["sources"]:
        assert "title" in source
        assert "url" in source
        assert "snippet" in source
```

Run tests:

```bash
cd backend
pytest tests/cognitiva/services/langgraph/ -v
```

## Migration Checklist

Use this checklist when migrating to MCP:

### Phase 1: Preparation

- [ ] Install MCP servers (see [Setup Guide](setup.md))
- [ ] Configure `config.json` (see [Configuration](configuration.md))
- [ ] Test MCP connection with `test_mcp.py`

### Phase 2: Integration

- [ ] Update tool imports in `nodes.py`
- [ ] Run existing tests to verify no breakage
- [ ] Test with MCP servers enabled
- [ ] Test with MCP servers disabled (fallback)

### Phase 3: Validation

- [ ] Run full test suite
- [ ] Manual testing of research workflow
- [ ] Performance testing
- [ ] Error handling verification

### Phase 4: Deployment

- [ ] Update Docker configuration (if needed)
- [ ] Update environment variables
- [ ] Deploy to staging
- [ ] Monitor logs for MCP connection issues
- [ ] Deploy to production

## Performance Considerations

### MCP Server Startup

First tool call is slower due to server initialization:

```python
# First call: ~1-2 seconds (server startup)
results1 = web_search_mcp("query 1")

# Subsequent calls: fast (server already running)
results2 = web_search_mcp("query 2")
```

### Optimization Strategies

1. **Pre-initialize toolkit:**

```python
# At application startup
from cognitiva.services.mcp import get_mcp_toolkit

async def startup():
    # Initialize once at startup
    await get_mcp_toolkit()
```

2. **Keep servers running in production:**

Enable servers in `config.json` that you use frequently, disable others.

3. **Connection pooling:**

The MCP toolkit reuses server connections automatically.

## Troubleshooting

### Tools Not Using MCP

**Symptom:** Tools work but always use custom implementation.

**Check:**

1. Is the MCP server enabled in `config.json`?
2. Are there any connection errors in logs?
3. Run `test_mcp.py` to verify MCP connection

### Fallback Always Triggered

**Symptom:** Tools always fall back to custom implementation.

**Solution:**

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable debug logging to see MCP connection attempts
from cognitiva.services.mcp import get_mcp_toolkit
toolkit = await get_mcp_toolkit()
```

Check logs for connection errors.

### Performance Degradation

**Symptom:** Slower response times after MCP integration.

**Solutions:**

1. Pre-initialize toolkit at startup
2. Use connection pooling
3. Monitor server health
4. Check server resource usage

## Best Practices

### 1. Use Fallback Pattern

Always provide fallback to custom tools:

```python
try:
    # Try MCP
    results = web_search_mcp(query)
except Exception:
    # Fall back to custom
    from cognitiva.services.langgraph.tools import web_search
    results = web_search(query)
```

This is already implemented in `tools.py`.

### 2. Initialize Early

Initialize MCP toolkit when your application starts:

```python
# app/main.py
from contextlib import asynccontextmanager
from cognitiva.services.mcp import get_mcp_toolkit

@asynccontextmanager
async def lifespan(app):
    # Startup: initialize MCP
    await get_mcp_toolkit()
    yield
    # Shutdown: cleanup handled automatically
```

### 3. Monitor MCP Health

Log MCP connection status:

```python
toolkit = await get_mcp_toolkit()
num_tools = len(toolkit.get_tools())

if num_tools == 0:
    logger.warning("No MCP tools loaded - using fallback")
else:
    logger.info(f"MCP ready with {num_tools} tools")
```

### 4. Test Both Paths

Test with MCP enabled and disabled:

```python
# Test with MCP
pytest tests/ -v

# Test without MCP (disable in config)
pytest tests/ -v
```

## Advanced Usage

### Custom Tool Selection

```python
from cognitiva.services.mcp import get_mcp_toolkit

async def get_research_tools():
    """Get only research-related MCP tools."""
    toolkit = await get_mcp_toolkit()
    all_tools = toolkit.get_tools()

    research_tools = [
        tool for tool in all_tools
        if any(kw in tool.name.lower()
               for kw in ['search', 'fetch', 'web'])
    ]

    return research_tools
```

### Conditional MCP Usage

```python
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.mcp.tools import web_search_mcp
from cognitiva.services.langgraph.tools import web_search

def research_node(state: ResearchState) -> ResearchState:
    """Use MCP for complex queries, custom for simple ones."""
    query = state["query"]

    # Use MCP for complex queries
    if len(query) > 50 or "advanced" in state.get("flags", []):
        results = web_search_mcp(query)
    else:
        # Use custom for simple queries
        results = web_search(query)

    # ... process results
    return state
```

## See Also

- [MCP API Reference](api.md)
- [MCP Configuration](configuration.md)
- [LangGraph Service](../langgraph/overview.md)
- [Testing Guide](../../testing.md)
