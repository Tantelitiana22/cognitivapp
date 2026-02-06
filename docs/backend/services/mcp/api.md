# MCP API Reference

This document provides the API reference for the Cognitiva MCP integration.

## Module: `cognitiva.services.mcp`

The MCP package provides MCP integration for LangGraph agents.

### Exports

```python
from cognitiva.services.mcp import (
    MCPToolkit,           # MCP toolkit class
    get_mcp_toolkit,      # Get global MCP toolkit instance
    web_search_mcp,       # MCP-enhanced web search
    web_fetch_mcp,        # MCP-enhanced web fetch
)
```

## MCP Client (`client.py`)

### `MCPToolkit`

Main class for managing MCP server connections and tools.

```python
class MCPToolkit:
    """Toolkit for managing MCP server connections and converting tools."""
```

#### Attributes

- `sessions: Dict[str, ClientSession]` - Active MCP server sessions
- `tools: List[Tool]` - List of LangChain-compatible tools
- `_stdio_transports: List[StdioServerParameters]` - Server transport configurations

#### Methods

##### `get_tools() -> List[Tool]`

Get all available MCP tools as LangChain-compatible tools.

```python
toolkit = await get_mcp_toolkit()
tools = toolkit.get_tools()

for tool in tools:
    print(f"{tool.name}: {tool.description}")
```

**Returns:** List of LangChain `Tool` objects.

##### `async def connect_server(name: str, command: str, args: List[str], env: Optional[Dict[str, str]] = None)`

Connect to an MCP server.

```python
await toolkit.connect_server(
    name="fetch",
    command="uvx",
    args=["mcp-server-fetch"],
    env=None
)
```

**Parameters:**

- `name` (str): Server identifier
- `command` (str): Command to execute
- `args` (List[str]): Command arguments
- `env` (Optional[Dict[str, str]]): Environment variables

**Raises:**

- `Exception`: If server connection fails

### Module Functions

#### `async def get_mcp_toolkit() -> MCPToolkit`

Get or create the global MCP toolkit instance.

```python
toolkit = await get_mcp_toolkit()
tools = toolkit.get_tools()
```

This function implements lazy initialization - the toolkit is created on first call and reused thereafter.

**Returns:** Global `MCPToolkit` instance with all configured servers connected.

#### `async def create_mcp_toolkit() -> MCPToolkit`

Create and configure an MCP toolkit from config.json.

```python
toolkit = await create_mcp_toolkit()
```

Loads server configuration from `config.json`, resolves environment variables, and connects to enabled servers.

**Returns:** New `MCPToolkit` instance.

**Configuration:** Reads from `cognitiva/services/mcp/config.json`.

### Internal Functions

#### `_resolve_env_vars(value: str) -> str`

Resolve environment variables in configuration values.

```python
# Resolves ${OUTPUTS_DIR} to actual value
path = _resolve_env_vars("${OUTPUTS_DIR}/data.db")
# Result: "/app/src/outputs/data.db"
```

**Parameters:**

- `value` (str): String potentially containing `${VAR_NAME}` placeholders

**Returns:** String with environment variables resolved.

**Defaults:**

- `OUTPUTS_DIR`: `/app/src/outputs`

#### `_load_mcp_config() -> Dict[str, Any]`

Load MCP configuration from config.json.

**Returns:** Configuration dictionary with environment variables resolved.

**File:** `cognitiva/services/mcp/config.json`

## MCP Tools (`tools.py`)

### `web_search_mcp(query: str, max_results: int = 10) -> List[Dict[str, str]]`

Perform web search using MCP or fallback to custom implementation.

```python
from cognitiva.services.mcp.tools import web_search_mcp

results = web_search_mcp("LangGraph tutorials", max_results=5)

for result in results:
    print(f"{result['title']}: {result['url']}")
```

**Parameters:**

- `query` (str): Search query
- `max_results` (int): Maximum number of results (default: 10)

**Returns:** List of dictionaries with keys:

- `title` (str): Result title
- `url` (str): Result URL
- `snippet` (str): Result description/snippet

**Fallback:** If MCP fetch server is unavailable, falls back to custom `web_search()` implementation from `cognitiva.services.langgraph.tools`.

### `web_fetch_mcp(url: str, max_chars: int = 5000) -> str`

Fetch web page content using MCP or fallback to custom implementation.

```python
from cognitiva.services.mcp.tools import web_fetch_mcp

content = web_fetch_mcp("https://example.com", max_chars=1000)
print(content)
```

**Parameters:**

- `url` (str): URL to fetch
- `max_chars` (int): Maximum characters to return (default: 5000)

**Returns:** String containing page content (text extracted from HTML).

**Fallback:** If MCP fetch server is unavailable, falls back to custom `web_fetch()` implementation from `cognitiva.services.langgraph.tools`.

### `async def call_llm_with_mcp_tools(chat_model, system_prompt: str, user_prompt: str) -> str`

Call LLM with access to all available MCP tools.

```python
from cognitiva.services.mcp.tools import call_llm_with_mcp_tools
from cognitiva.services.langgraph.tools import create_chat_model

chat_model = create_chat_model()
response = await call_llm_with_mcp_tools(
    chat_model=chat_model,
    system_prompt="You are a research assistant.",
    user_prompt="Find information about LangGraph"
)
print(response)
```

**Parameters:**

- `chat_model`: LangChain chat model instance
- `system_prompt` (str): System/instruction prompt
- `user_prompt` (str): User query

**Returns:** String containing LLM response after using MCP tools.

**Tools Available:** All tools from connected MCP servers.

### `get_mcp_tools() -> List[Tool]`

Get all loaded MCP tools.

```python
from cognitiva.services.mcp.tools import get_mcp_tools

tools = get_mcp_tools()
print(f"Available MCP tools: {len(tools)}")
```

**Returns:** List of LangChain `Tool` objects from all connected MCP servers.

## Usage Examples

### Basic MCP Connection

```python
import asyncio
from cognitiva.services.mcp import get_mcp_toolkit

async def main():
    # Get toolkit (auto-connects to enabled servers)
    toolkit = await get_mcp_toolkit()

    # List available tools
    tools = toolkit.get_tools()
    print(f"Connected to {len(tools)} MCP tools:")
    for tool in tools:
        print(f"  - {tool.name}")

asyncio.run(main())
```

### Use MCP-Enhanced Tools

```python
from cognitiva.services.mcp.tools import web_search_mcp, web_fetch_mcp

# Web search
results = web_search_mcp("Python async best practices", max_results=3)
for result in results:
    # Fetch full content
    content = web_fetch_mcp(result['url'], max_chars=1000)
    print(f"\n{result['title']}\n{content}\n")
```

### LangGraph Integration

```python
from cognitiva.services.mcp import get_mcp_toolkit
from langchain.agents import create_react_agent
from cognitiva.services.langgraph.tools import create_chat_model

async def create_agent():
    # Get MCP tools
    toolkit = await get_mcp_toolkit()
    tools = toolkit.get_tools()

    # Create agent with MCP tools
    chat_model = create_chat_model()
    agent = create_react_agent(
        llm=chat_model,
        tools=tools,
        # ... other config
    )

    return agent
```

### Custom Tool Selection

```python
from cognitiva.services.mcp import get_mcp_toolkit

async def get_specific_tools():
    toolkit = await get_mcp_toolkit()
    all_tools = toolkit.get_tools()

    # Filter to only fetch-related tools
    fetch_tools = [
        tool for tool in all_tools
        if 'fetch' in tool.name.lower()
    ]

    return fetch_tools
```

## Error Handling

### Connection Failures

```python
from cognitiva.services.mcp import get_mcp_toolkit

try:
    toolkit = await get_mcp_toolkit()
    tools = toolkit.get_tools()
except Exception as e:
    print(f"MCP connection failed: {e}")
    # Fall back to custom tools
    from cognitiva.services.langgraph.tools import web_search, web_fetch
```

### Tool Fallback

MCP tools automatically fall back to custom implementations:

```python
from cognitiva.services.mcp.tools import web_search_mcp

# This will work whether MCP is available or not
results = web_search_mcp("query")
# Uses MCP if available, else custom implementation
```

## Type Hints

```python
from typing import List, Dict, Any, Optional
from langchain_core.tools import Tool

# MCP toolkit
toolkit: MCPToolkit = await get_mcp_toolkit()

# LangChain tools
tools: List[Tool] = toolkit.get_tools()

# Search results
results: List[Dict[str, str]] = web_search_mcp("query")

# Fetched content
content: str = web_fetch_mcp("https://example.com")
```

## See Also

- [MCP Configuration](configuration.md)
- [MCP Setup Guide](setup.md)
- [LangGraph Integration](integration.md)
