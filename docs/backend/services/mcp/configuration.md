# MCP Configuration

This document explains how to configure MCP servers in Cognitiva.

## Configuration File Location

The MCP configuration is stored in:

```
backend/src/cognitiva/services/mcp/config.json
```

## Configuration Structure

The configuration file has the following structure:

```json
{
  "servers": {
    "<server-name>": {
      "command": "<executable>",
      "args": ["<arg1>", "<arg2>"],
      "env": {
        "<ENV_VAR>": "<value>"
      },
      "enabled": true|false,
      "description": "<optional description>"
    }
  },
  "settings": {
    // Optional global settings
  }
}
```

## Environment Variable Substitution

The configuration supports environment variable substitution using `${VAR_NAME}` syntax.

### Features

- Use `${VAR_NAME}` anywhere in configuration values
- Works in `args` arrays and `env` dictionaries
- Default values for common variables
- Prevents hardcoded paths

### Supported Variables

| Variable           | Default Value      | Description                          |
| ------------------ | ------------------ | ------------------------------------ |
| `${OUTPUTS_DIR}`   | `/app/src/outputs` | Output directory for generated files |
| `${BRAVE_API_KEY}` | _(none)_           | API key for Brave Search             |
| `${GITHUB_TOKEN}`  | _(none)_           | GitHub personal access token         |

### Example Usage

```json
{
  "servers": {
    "filesystem": {
      "args": ["mcp-server-filesystem", "${OUTPUTS_DIR}"],
      "enabled": true
    },
    "brave-search": {
      "args": ["mcp-server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "${BRAVE_API_KEY}"
      },
      "enabled": false
    }
  }
}
```

When loaded, `${OUTPUTS_DIR}` is replaced with the actual path from the environment variable.

## Server Configurations

### Fetch Server

Web content retrieval and scraping.

```json
{
  "fetch": {
    "command": "uvx",
    "args": ["mcp-server-fetch"],
    "enabled": true,
    "description": "Web content retrieval"
  }
}
```

**Capabilities:**

- Fetch web page content
- Extract text from HTML
- Handle various content types

**Usage:**

```python
from cognitiva.services.mcp.tools import web_fetch_mcp

content = web_fetch_mcp("https://example.com")
```

### Filesystem Server

File system operations.

```json
{
  "filesystem": {
    "command": "uvx",
    "args": ["mcp-server-filesystem", "${OUTPUTS_DIR}"],
    "enabled": false,
    "description": "Filesystem operations - uses OUTPUTS_DIR env var"
  }
}
```

**Capabilities:**

- Read files
- Write files
- List directories
- File operations scoped to specified directory

**Security Note:** The filesystem server is **disabled by default**. Only enable it if needed, and always scope it to a specific directory using `${OUTPUTS_DIR}`.

### SQLite Server

SQLite database queries.

```json
{
  "sqlite": {
    "command": "uvx",
    "args": ["mcp-server-sqlite", "--db-path", "${OUTPUTS_DIR}/data.db"],
    "enabled": false,
    "description": "SQLite database queries"
  }
}
```

**Capabilities:**

- Execute SQL queries
- Read database schema
- Query results

### GitHub Server

GitHub API access.

```json
{
  "github": {
    "command": "uvx",
    "args": ["mcp-server-github"],
    "env": {
      "GITHUB_TOKEN": "${GITHUB_TOKEN}"
    },
    "enabled": false,
    "description": "GitHub API access - requires GITHUB_TOKEN env var"
  }
}
```

**Capabilities:**

- Search repositories
- Read file contents
- List issues and pull requests
- Create issues (with proper permissions)

**Setup:** Requires a GitHub personal access token. Set `GITHUB_TOKEN` in your environment:

```bash
export GITHUB_TOKEN=ghp_your_token_here
```

### Brave Search Server

Brave search engine integration.

```json
{
  "brave-search": {
    "command": "uvx",
    "args": ["mcp-server-brave-search"],
    "env": {
      "BRAVE_API_KEY": "${BRAVE_API_KEY}"
    },
    "enabled": false,
    "description": "Brave search engine"
  }
}
```

**Capabilities:**

- Web search
- News search
- Image search (depending on API tier)

**Setup:** Requires a Brave Search API key. Get one at [Brave Search API](https://brave.com/search/api/) and set in environment:

```bash
export BRAVE_API_KEY=your_api_key_here
```

## Enabling/Disabling Servers

To enable or disable a server, change the `enabled` field:

```json
{
  "fetch": {
    "enabled": true // ← Change to false to disable
  }
}
```

Disabled servers will not be connected when the MCP toolkit initializes.

## Custom Server Configuration

You can add custom MCP servers to the configuration:

```json
{
  "servers": {
    "my-custom-server": {
      "command": "python",
      "args": ["-m", "my_mcp_server"],
      "env": {
        "CUSTOM_API_KEY": "${CUSTOM_API_KEY}"
      },
      "enabled": true,
      "description": "My custom MCP server"
    }
  }
}
```

## Configuration Loading

The configuration is loaded automatically when you use MCP tools:

```python
from cognitiva.services.mcp import get_mcp_toolkit

# Configuration is loaded automatically
toolkit = await get_mcp_toolkit()
```

### Loading Process

1. Read `config.json` from package directory
2. Resolve environment variables (`${VAR_NAME}`)
3. Connect to enabled servers
4. Convert server tools to LangChain-compatible format

### Error Handling

If the configuration file is not found or invalid:

- A warning is logged
- An empty configuration is used (no servers)
- MCP tools fall back to custom implementations

## Best Practices

### 1. Use Environment Variables

**Don't:**

```json
{
  "args": ["mcp-server-filesystem", "/home/user/projects/cognitiva/outputs"]
}
```

**Do:**

```json
{
  "args": ["mcp-server-filesystem", "${OUTPUTS_DIR}"]
}
```

### 2. Disable Unused Servers

Only enable servers you actually use to:

- Reduce startup time
- Minimize resource usage
- Improve security

### 3. Scope Filesystem Access

Always specify a directory when using the filesystem server:

```json
{
  "args": ["mcp-server-filesystem", "${OUTPUTS_DIR}"] // ← Scoped to outputs only
}
```

### 4. Secure API Keys

Never hardcode API keys in `config.json`:

```json
{
  "env": {
    "BRAVE_API_KEY": "${BRAVE_API_KEY}" // ← Use env var, not literal key
  }
}
```

### 5. Add Descriptions

Include descriptions for custom servers:

```json
{
  "my-server": {
    "description": "What this server does and when to use it"
    // ...
  }
}
```

## Validation

Test your configuration:

```bash
cd backend
python -m tests.cognitiva.services.langgraph.test_mcp_config
```

This verifies:

- Environment variables are resolved
- No hardcoded paths
- Server configurations are valid

## See Also

- [MCP Setup Guide](setup.md)
- [MCP API Reference](api.md)
- [LangGraph Integration](integration.md)
