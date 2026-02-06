# MCP Setup

This guide walks you through setting up MCP integration in Cognitiva.

## Prerequisites

- Python 3.11+
- Backend environment configured (see [Backend Setup](../../setup.md))
- Optional: `uvx` for running MCP servers (recommended)

## Installation

### 1. Install MCP Servers

You can install MCP servers using either `pip` or `uvx` (recommended).

#### Using uvx (Recommended)

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Test MCP servers
uvx mcp-server-fetch --version
uvx mcp-server-filesystem --version
```

#### Using pip

```bash
# Install commonly used servers
pip install mcp-server-fetch mcp-server-filesystem

# Optional: Install additional servers
pip install mcp-server-sqlite mcp-server-github mcp-server-brave-search
```

### 2. Configure Environment Variables

The MCP client uses environment variables for configuration. Set these in your `.env` file:

```bash
# Backend .env file

# Output directory (already set in docker-compose.yml)
OUTPUTS_DIR=/app/src/outputs

# Optional: API keys for specific MCP servers
BRAVE_API_KEY=your_brave_api_key_here
GITHUB_TOKEN=your_github_token_here
```

!!! note "Docker Environment"
`OUTPUTS_DIR` is automatically set to `/app/src/outputs` in `docker-compose.yml`. You only need to set it if running outside Docker.

### 3. Configure MCP Servers

Edit [`backend/src/cognitiva/services/mcp/config.json`](configuration.md) to enable/disable servers:

```json
{
  "servers": {
    "fetch": {
      "command": "uvx",
      "args": ["mcp-server-fetch"],
      "enabled": true,
      "description": "Web content retrieval"
    },
    "filesystem": {
      "command": "uvx",
      "args": ["mcp-server-filesystem", "${OUTPUTS_DIR}"],
      "enabled": false,
      "description": "Filesystem operations"
    }
  }
}
```

## Quick Start

### Test MCP Integration

Create a test script to verify MCP is working:

```python
import asyncio
from cognitiva.services.mcp import get_mcp_toolkit

async def test_mcp():
    """Test MCP server connection."""
    toolkit = await get_mcp_toolkit()
    tools = toolkit.get_tools()

    print(f"Connected to MCP. Available tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}")

if __name__ == "__main__":
    asyncio.run(test_mcp())
```

Run the test:

```bash
cd backend
python -m test_mcp_connection
```

### Use MCP-Enhanced Tools

Replace your existing tool imports with MCP-enhanced versions:

```python
# Before
from cognitiva.services.langgraph.tools import web_search, web_fetch

# After (automatic MCP fallback)
from cognitiva.services.mcp.tools import (
    web_search_mcp as web_search,
    web_fetch_mcp as web_fetch
)

# Use tools as normal - MCP is transparent
results = web_search("LangGraph tutorials", max_results=5)
content = web_fetch("https://example.com")
```

The tools automatically use MCP servers if available, otherwise fall back to custom implementations.

## Docker Integration

### Update Dockerfile (if needed)

If you're using `uvx` instead of `pip`, ensure it's available in your Docker image:

```dockerfile
# Install uv for running MCP servers
RUN pip install uv
```

This is already included in the current Dockerfile.

### Docker Compose Configuration

The `docker-compose.yml` already includes the necessary environment variables:

```yaml
services:
  backend:
    environment:
      - OUTPUTS_DIR=/app/src/outputs
    volumes:
      - ./backend/src/outputs:/app/src/outputs
```

## Verification

### 1. Check MCP Server Installation

```bash
# Verify servers can be executed
uvx mcp-server-fetch --version
uvx mcp-server-filesystem --version
```

### 2. Run MCP Tests

```bash
cd backend
pytest tests/cognitiva/services/langgraph/test_mcp.py -v
```

Expected output:

```
tests/cognitiva/services/langgraph/test_mcp.py::test_mcp_connection PASSED
tests/cognitiva/services/langgraph/test_mcp.py::test_web_search_mcp PASSED
tests/cognitiva/services/langgraph/test_mcp.py::test_web_fetch_mcp PASSED
tests/cognitiva/services/langgraph/test_mcp.py::test_mcp_fallback_mechanism PASSED
```

### 3. Check Configuration Loading

```bash
cd backend
python -m tests.cognitiva.services.langgraph.test_mcp_config
```

This verifies:

- Environment variables are resolved correctly
- No hardcoded paths in configuration
- `${OUTPUTS_DIR}` is properly substituted

## Troubleshooting

### MCP Server Not Found

**Error:** `FileNotFoundError: [Errno 2] No such file or directory: 'uvx'`

**Solution:** Install uv:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or use `pip` instead in `config.json`:

```json
{
  "command": "python",
  "args": ["-m", "mcp.server.fetch"]
}
```

### MCP Server Not Connecting

**Error:** Timeout or connection refused

**Solution:** Check server initialization:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from cognitiva.services.mcp import get_mcp_toolkit
toolkit = await get_mcp_toolkit()  # Check logs
```

### Tools Not Appearing

**Error:** `toolkit.get_tools()` returns empty list

**Solution:** Verify servers are enabled in `config.json`:

```json
{
  "servers": {
    "fetch": {
      "enabled": true // ← Must be true
    }
  }
}
```

### Environment Variable Not Resolved

**Error:** Path contains `${OUTPUTS_DIR}` literally

**Solution:** Ensure variable is set before starting application:

```bash
# Check variable is set
echo $OUTPUTS_DIR

# Set if missing
export OUTPUTS_DIR=/app/src/outputs
```

For Docker, add to `docker-compose.yml`.

## Next Steps

- [Configure MCP servers](configuration.md)
- [MCP API reference](api.md)
- [Integrate MCP with LangGraph](integration.md)
