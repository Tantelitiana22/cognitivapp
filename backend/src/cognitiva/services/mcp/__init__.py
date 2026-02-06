"""MCP (Model Context Protocol) integration for Cognitiva.

This package provides MCP client functionality for connecting to
MCP servers and using their tools in LangGraph agents.
"""

from cognitiva.services.mcp.client import MCPToolkit, get_mcp_toolkit
from cognitiva.services.mcp.tools import (
    get_mcp_tools,
    web_fetch_mcp,
    web_search_mcp,
)

__all__ = [
    "MCPToolkit",
    "get_mcp_toolkit",
    "web_search_mcp",
    "web_fetch_mcp",
]
