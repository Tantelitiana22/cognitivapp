"""Enhanced tools using MCP for research workflow.

This module provides MCP-enhanced versions of research tools,
allowing dynamic tool loading from MCP servers.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Dict, List

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from cognitiva.services.mcp.client import get_mcp_toolkit

logger = logging.getLogger(__name__)


async def get_mcp_tools() -> List:
    """Get all available tools from connected MCP servers.

    Returns:
        List of LangChain Tool instances from MCP servers
    """
    toolkit = await get_mcp_toolkit()
    return toolkit.get_tools()


def web_search_mcp(query: str, max_results: int = 3) -> List[Dict[str, str]]:
    """Search using MCP fetch server (if available), fallback to custom implementation.

    Args:
        query: Search query
        max_results: Maximum number of results to return

    Returns:
        List of search results with title and URL
    """
    try:
        loop = asyncio.get_event_loop()
        toolkit = loop.run_until_complete(get_mcp_toolkit())

        # Look for a search tool from MCP servers
        for tool in toolkit.get_tools():
            if "search" in tool.name.lower():
                result = tool.invoke({"query": query, "max_results": max_results})
                logger.info(f"Used MCP tool: {tool.name}")
                return result

        # Fallback to custom implementation
        logger.info("No MCP search tool found, using custom implementation")
        from cognitiva.services.langgraph.tools import web_search

        return web_search(query, max_results)

    except Exception as e:
        logger.error(f"Error in MCP web search: {e}")
        # Fallback to custom implementation
        from cognitiva.services.langgraph.tools import web_search

        return web_search(query, max_results)


def web_fetch_mcp(url: str, max_chars: int = 1800) -> str:
    """Fetch webpage content using MCP (if available), fallback to custom implementation.

    Args:
        url: URL to fetch
        max_chars: Maximum characters to return

    Returns:
        Webpage content as text
    """
    try:
        loop = asyncio.get_event_loop()
        toolkit = loop.run_until_complete(get_mcp_toolkit())

        # Look for a fetch tool from MCP servers
        for tool in toolkit.get_tools():
            if "fetch" in tool.name.lower():
                result = tool.invoke({"url": url})
                logger.info(f"Used MCP tool: {tool.name}")
                return result[:max_chars]

        # Fallback to custom implementation
        logger.info("No MCP fetch tool found, using custom implementation")
        from cognitiva.services.langgraph.tools import web_fetch

        return web_fetch(url, max_chars)

    except Exception as e:
        logger.error(f"Error in MCP web fetch: {e}")
        # Fallback to custom implementation
        from cognitiva.services.langgraph.tools import web_fetch

        return web_fetch(url, max_chars)


def call_llm_with_mcp_tools(
    chat_model: BaseChatModel,
    system_prompt: str,
    user_prompt: str,
) -> str:
    """Call LLM with access to MCP tools for enhanced capabilities.

    This demonstrates how to provide MCP tools to an LLM agent.

    Args:
        chat_model: LangChain chat model
        system_prompt: System message content
        user_prompt: User message content

    Returns:
        LLM response as string
    """
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]

    try:
        # Get MCP tools
        loop = asyncio.get_event_loop()
        mcp_tools = loop.run_until_complete(get_mcp_tools())

        if mcp_tools:
            logger.info(f"LLM has access to {len(mcp_tools)} MCP tools")
            # Bind tools to the model (if supported)
            if hasattr(chat_model, "bind_tools"):
                chat_model_with_tools = chat_model.bind_tools(mcp_tools)
                response = chat_model_with_tools.invoke(messages)
            else:
                # Model doesn't support tool binding, proceed without tools
                response = chat_model.invoke(messages)
        else:
            logger.info("No MCP tools available, using standard LLM call")
            response = chat_model.invoke(messages)

        # Ensure we return a string (content can be str or list when tools are used)
        content = response.content
        if isinstance(content, str):
            return content
        else:
            # If content is a list (tool calls), convert to string representation
            return str(content)

    except Exception as e:
        logger.error(f"Error calling LLM with MCP tools: {e}")
        # Fallback to standard call
        response = chat_model.invoke(messages)
        content = response.content
        return str(content) if not isinstance(content, str) else content
