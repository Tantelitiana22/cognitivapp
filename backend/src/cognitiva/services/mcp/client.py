"""MCP client integration for LangGraph agents.

This module provides functions to connect to MCP servers and convert
their tools into LangChain-compatible tools for use in agents.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List

from langchain_core.tools import Tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

logger = logging.getLogger(__name__)


class MCPToolkit:
    """Manages MCP server connections and provides LangChain tools."""

    def __init__(self):
        self.sessions: Dict[str, ClientSession] = {}
        self.tools: List[Tool] = []
        self._exit_stacks: List[Any] = []  # Store context exit handlers

    async def connect_server(
        self,
        server_name: str,
        command: str,
        args: List[str] | None = None,
        env: Dict[str, str] | None = None,
    ) -> None:
        """Connect to an MCP server via stdio.

        Args:
            server_name: Unique identifier for this server
            command: Command to start the server (e.g., "python", "node")
            args: Command arguments (e.g., ["-m", "mcp_server_fetch"])
            env: Environment variables for the server process
        """
        if server_name in self.sessions:
            logger.warning(f"Server {server_name} already connected")
            return

        server_params = StdioServerParameters(
            command=command,
            args=args or [],
            env=env,
        )

        try:
            # Create stdio transport context manager and enter it
            stdio_context = stdio_client(server_params)
            read_stream, write_stream = await stdio_context.__aenter__()

            # Store the exit handler for cleanup
            self._exit_stacks.append(stdio_context)

            # Initialize session
            session = ClientSession(read_stream, write_stream)
            await session.initialize()

            self.sessions[server_name] = session
            logger.info(f"Connected to MCP server: {server_name}")

            # Convert MCP tools to LangChain tools
            await self._load_tools_from_session(server_name, session)

        except Exception as e:
            logger.error(f"Failed to connect to {server_name}: {e}")
            raise

    async def _load_tools_from_session(
        self, server_name: str, session: ClientSession
    ) -> None:
        """Load tools from an MCP session and convert to LangChain tools."""
        try:
            # List available tools from the MCP server
            tools_result = await session.list_tools()

            for tool_info in tools_result.tools:
                # Create a LangChain tool wrapper for each MCP tool
                langchain_tool = self._create_langchain_tool(
                    server_name, session, tool_info
                )
                self.tools.append(langchain_tool)
                logger.info(f"Loaded tool: {tool_info.name} from {server_name}")

        except Exception as e:
            logger.error(f"Failed to load tools from {server_name}: {e}")
            raise

    def _create_langchain_tool(
        self, server_name: str, session: ClientSession, tool_info: Any
    ) -> Tool:
        """Create a LangChain Tool from an MCP tool.

        Args:
            server_name: Name of the MCP server providing this tool
            session: Active MCP session
            tool_info: MCP tool information

        Returns:
            LangChain Tool instance
        """

        async def _call_mcp_tool(**kwargs: Any) -> str:
            """Async wrapper to call the MCP tool."""
            try:
                result = await session.call_tool(tool_info.name, arguments=kwargs)
                # Extract content from MCP response
                if result.content:
                    content_parts = []
                    for item in result.content:
                        if isinstance(item, TextContent):
                            content_parts.append(item.text)
                        else:
                            # Handle other content types (ImageContent, AudioContent, etc.)
                            content_parts.append(str(item))
                    return "\n".join(content_parts)
                return ""
            except Exception as e:
                logger.error(f"Error calling MCP tool {tool_info.name}: {e}")
                return f"Error: {str(e)}"

        def sync_wrapper(**kwargs: Any) -> str:
            """Synchronous wrapper for LangChain compatibility."""
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            return loop.run_until_complete(_call_mcp_tool(**kwargs))

        description = tool_info.description or f"MCP tool: {tool_info.name}"

        return Tool(
            name=f"{server_name}_{tool_info.name}",
            description=description,
            func=sync_wrapper,
        )

    async def disconnect_all(self) -> None:
        """Disconnect from all MCP servers."""
        # Clean up stdio contexts (which will close the sessions)
        for stdio_context in self._exit_stacks:
            try:
                await stdio_context.__aexit__(None, None, None)
            except Exception as e:
                logger.error(f"Error closing stdio context: {e}")

        self.sessions.clear()
        self.tools.clear()
        self._exit_stacks.clear()
        logger.info("Disconnected from all MCP servers")

    def get_tools(self) -> List[Tool]:
        """Get all loaded LangChain tools."""
        return self.tools


def _resolve_env_vars(value: str) -> str:
    """Resolve environment variables in a string.

    Supports ${VAR_NAME} syntax.
    Falls back to /app/src/outputs for OUTPUTS_DIR if not set.

    Args:
        value: String potentially containing ${VAR_NAME} placeholders

    Returns:
        String with environment variables resolved
    """

    def replacer(match):
        var_name = match.group(1)
        # Special handling for OUTPUTS_DIR with fallback
        if var_name == "OUTPUTS_DIR":
            return os.getenv(var_name, "/app/src/outputs")
        return os.getenv(var_name, "")

    return re.sub(r"\$\{([^}]+)\}", replacer, value)


def _load_mcp_config() -> Dict[str, Any]:
    """Load MCP configuration from config.json.

    Returns:
        Configuration dictionary with environment variables resolved
    """
    config_path = Path(__file__).parent / "config.json"

    if not config_path.exists():
        logger.warning(f"MCP config not found at {config_path}")
        return {"servers": {}, "settings": {}}

    try:
        with open(config_path) as f:
            config = json.load(f)

        # Resolve environment variables in config
        for server_name, server_config in config.get("servers", {}).items():
            # Resolve env vars in args
            if "args" in server_config:
                server_config["args"] = [
                    _resolve_env_vars(arg) if isinstance(arg, str) else arg
                    for arg in server_config["args"]
                ]

            # Resolve env vars in env dict
            if "env" in server_config:
                server_config["env"] = {
                    k: _resolve_env_vars(v) if isinstance(v, str) else v
                    for k, v in server_config["env"].items()
                }

        return config

    except Exception as e:
        logger.error(f"Failed to load MCP config: {e}")
        return {"servers": {}, "settings": {}}


async def create_mcp_toolkit() -> MCPToolkit:
    """Create and configure an MCP toolkit from config.json.

    Loads server configuration from config.json and connects to
    enabled servers. Environment variables in the config are resolved.

    Returns:
        Configured MCPToolkit instance
    """
    toolkit = MCPToolkit()
    config = _load_mcp_config()

    servers = config.get("servers", {})

    for server_name, server_config in servers.items():
        # Skip if not enabled
        if not server_config.get("enabled", False):
            logger.debug(f"Skipping disabled MCP server: {server_name}")
            continue

        try:
            await toolkit.connect_server(
                server_name=server_name,
                command=server_config["command"],
                args=server_config.get("args", []),
                env=server_config.get("env"),
            )
            logger.info(f"Connected to MCP server: {server_name}")
        except Exception as e:
            logger.warning(f"Could not connect to {server_name} server: {e}")

    return toolkit


# Global toolkit instance for reuse
_TOOLKIT: MCPToolkit | None = None


async def get_mcp_toolkit() -> MCPToolkit:
    """Get or create the global MCP toolkit instance."""
    global _TOOLKIT
    if _TOOLKIT is None:
        _TOOLKIT = await create_mcp_toolkit()
    return _TOOLKIT
