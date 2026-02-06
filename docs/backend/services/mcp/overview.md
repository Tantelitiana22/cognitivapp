# MCP Overview

## What is MCP?

MCP (Model Context Protocol) provides a standardized way for LLM applications to access external tools and data sources. Instead of hardcoding tools, you connect to MCP servers that provide capabilities dynamically.

## Is MCP Necessary?

Not strictly necessary, but **highly recommended** for production use.

### ✅ Benefits of Using MCP

1. **Modularity**: Tools are external processes, not hardcoded in your application
2. **Extensibility**: Add new capabilities by simply installing MCP servers
3. **Maintainability**: Community maintains MCP servers - less code to maintain
4. **Reusability**: Share MCP servers across multiple projects and agents
5. **Testability**: Test tools independently from your agent logic
6. **Scalability**: Tools can run on different machines/containers

### ❌ When You Don't Need MCP

- Quick prototypes or proof-of-concept demos
- Very simple single-purpose agents
- No need for external tools or data sources
- Extremely resource-constrained environments

## Architecture

```
┌─────────────────┐
│  LangGraph      │
│  Agent          │
└────────┬────────┘
         │
         │ uses
         ▼
┌─────────────────┐
│  MCP Toolkit    │
│  (client.py)    │
└────────┬────────┘
         │
         │ connects to
         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  MCP Server     │     │  MCP Server     │     │  MCP Server     │
│  (Fetch)        │     │  (Filesystem)   │     │  (GitHub)       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Components

The Cognitiva MCP integration consists of:

### 1. **client.py**

Core MCP client that:

- Connects to MCP servers via stdio
- Converts MCP tools to LangChain-compatible tools
- Manages server lifecycle and connections
- Resolves environment variables in configuration

### 2. **tools.py**

MCP-enhanced tool implementations:

- `web_search_mcp()` - Web search using MCP with fallback to custom implementation
- `web_fetch_mcp()` - Web content retrieval with fallback
- `call_llm_with_mcp_tools()` - LLM with access to all MCP tools

All tools include **automatic fallback** to custom implementations if MCP servers are unavailable.

### 3. **config.json**

Server configuration file:

- Defines which MCP servers to connect to
- Specifies command, arguments, and environment variables
- Supports environment variable substitution (`${VAR_NAME}`)
- Enable/disable servers without code changes

### 4. **example_integration.py**

Example LangGraph workflow showing:

- How to integrate MCP into existing workflows
- MCP-enhanced research node
- Gradual migration path from custom tools to MCP

## Benefits Over Custom Tools

| Aspect            | Custom Tools            | MCP Tools                   |
| ----------------- | ----------------------- | --------------------------- |
| **Extensibility** | Need to modify code     | Just add MCP server         |
| **Maintenance**   | You maintain everything | Community maintains servers |
| **Reusability**   | Specific to your app    | Shareable across apps       |
| **Testing**       | Mock in your tests      | Test servers independently  |
| **Deployment**    | All in one container    | Can be separate services    |

## Available MCP Servers

### Official MCP Servers

- **fetch** - Web content retrieval and scraping
- **filesystem** - File system operations
- **sqlite** - SQLite database queries
- **github** - GitHub API access
- **brave-search** - Brave search engine integration

### Custom MCP Servers

You can create custom MCP servers for:

- Internal database connections
- Proprietary APIs
- Custom data sources
- Specialized business logic tools

See [Creating Custom MCP Servers](https://modelcontextprotocol.io/docs/guides/building-servers) for details.

## Migration Path

We recommend a gradual migration approach:

### Phase 1: Current State

- Custom `web_search` and `web_fetch` in [tools.py](../langgraph/tools.md)
- Works but limited to manually implemented tools

### Phase 2: MCP with Fallback (Recommended)

- Use MCP-enhanced tools from `tools.py`
- Automatically uses MCP servers when available
- Falls back to custom implementations
- **Zero risk, additive enhancement**

### Phase 3: Full MCP

- Rely on MCP servers for all external tools
- Remove custom tool implementations
- Connect to multiple specialized MCP servers

### Phase 4: Advanced

- Create custom MCP servers for your specific needs
- Share MCP servers across multiple agents
- Distribute MCP servers across different services

## Recommended Approach

**Start with Phase 2** (MCP with Fallback):

1. Keep your existing code working
2. Add MCP integration alongside current tools
3. Test with MCP servers when available
4. Automatic fallback to custom tools
5. Gradually transition as you gain confidence

This approach is implemented in our [tools.py](api.md) module - just import from `cognitiva.services.mcp` instead of `cognitiva.services.langgraph.tools`.

## Resources

- [MCP Official Documentation](https://modelcontextprotocol.io/)
- [MCP Servers Repository](https://github.com/modelcontextprotocol/servers)
- [Creating Custom MCP Servers](https://modelcontextprotocol.io/docs/guides/building-servers)
