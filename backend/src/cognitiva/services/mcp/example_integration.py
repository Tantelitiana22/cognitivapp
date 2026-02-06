"""Example: LangGraph research workflow enhanced with MCP.

This demonstrates how to integrate MCP tools into the existing research workflow.
You can gradually migrate from custom tools to MCP tools.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, StateGraph

from cognitiva.services.mcp.client import get_mcp_toolkit
from cognitiva.services.mcp.tools import web_fetch_mcp, web_search_mcp
from cognitiva.services.langgraph.nodes import (
    draft_node,
    final_node,
    prepare_state,
    publish_node,
)
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.langgraph.tools import create_chat_model


def research_node_with_mcp(state: ResearchState) -> ResearchState:
    """Enhanced research node using MCP tools with custom fallback.

    This version uses MCP-enhanced web search and fetch if available,
    automatically falling back to custom implementations.

    MCP is leveraged through:
    - web_search_mcp(): Uses MCP fetch server if available, else custom search
    - web_fetch_mcp(): Uses MCP fetch server if available, else custom fetch
    """
    query = state["query"]
    max_sources = state["max_sources"]

    print(f"\n🔍 Researching with MCP-enhanced tools: {query}")
    sources = []
    try:
        # Use MCP-enhanced search (fallback to custom if MCP unavailable)
        # This automatically tries MCP servers first, then falls back
        results = web_search_mcp(query, max_results=max_sources)
        print(f"   Found {len(results)} results")

        for result in results:
            try:
                # Use MCP-enhanced fetch (fallback to custom if MCP unavailable)
                snippet = web_fetch_mcp(result["url"], max_chars=1000)
                print(f"   ✓ Fetched: {result['title'][:50]}...")
                sources.append(
                    {
                        "title": result["title"],
                        "url": result["url"],
                        "snippet": snippet,
                    }
                )
            except Exception as fetch_exc:
                print(f"   ✗ Failed to fetch {result['url']}: {fetch_exc}")
                sources.append(
                    {
                        "title": result["title"],
                        "url": result["url"],
                        "snippet": f"Could not fetch: {fetch_exc}",
                    }
                )
    except Exception as exc:
        sources = [
            {
                "title": "Search error",
                "url": "",
                "snippet": f"Search failed: {exc}",
            }
        ]

    state["sources"] = sources
    return state


def build_graph_with_mcp(chat_model: Optional[BaseChatModel] = None) -> Any:
    """Build research workflow graph with MCP-enhanced tools.

    This graph uses MCP tools for research while keeping the rest
    of the workflow unchanged.

    Args:
        chat_model: Optional chat model to use

    Returns:
        Compiled LangGraph workflow with MCP integration
    """
    if chat_model is None:
        chat_model = create_chat_model()

    graph = StateGraph(ResearchState)

    # Add nodes - using MCP-enhanced research node
    graph.add_node("prepare", prepare_state)
    graph.add_node("research", research_node_with_mcp)  # MCP-enhanced!
    graph.add_node("draft", draft_node(chat_model))
    graph.add_node("publish", publish_node)
    graph.add_node("final", final_node)

    # Define workflow
    graph.set_entry_point("prepare")
    graph.add_edge("prepare", "research")
    graph.add_edge("research", "draft")
    graph.add_edge("draft", "publish")
    graph.add_edge("publish", "final")
    graph.add_edge("final", END)

    return graph.compile()


async def initialize_mcp_servers():
    """Initialize MCP servers before running the workflow.

    Call this during application startup to connect to MCP servers.
    """
    toolkit = await get_mcp_toolkit()
    tools = toolkit.get_tools()
    print(f"✅ Initialized {len(tools)} MCP tools")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description[:60]}...")


def demo_mcp_workflow():
    """Demo function showing how to use the MCP-enhanced workflow.

    MCP Integration Points:
    1. initialize_mcp_servers() - Connects to MCP servers (e.g., fetch server)
    2. research_node_with_mcp - Uses web_search_mcp() and web_fetch_mcp()
       - These functions automatically use MCP servers when available
       - Fall back to custom implementations if MCP unavailable
       - Check the logs to see which is being used
    """
    print("\n" + "=" * 60)
    print("MCP-ENHANCED RESEARCH WORKFLOW DEMO")
    print("=" * 60)

    # Initialize MCP servers
    print("\n1. Initializing MCP servers...")
    asyncio.run(initialize_mcp_servers())

    # Build graph with MCP support
    print("\n2. Building LangGraph workflow with MCP tools...")
    graph = build_graph_with_mcp()
    print("   Graph built with research_node_with_mcp")
    print("   This node uses web_search_mcp() and web_fetch_mcp()")

    # Run the workflow
    print("\n3. Running workflow...")
    result = graph.invoke(
        {
            "message": "What are the latest developments in LangGraph?",
            "context": {
                "max_sources": 3,
                "output_format": "markdown",
                "title": "LangGraph Developments",
            },
        }
    )

    print("\n" + "=" * 60)
    print("WORKFLOW RESULT")
    print("=" * 60)
    print(f"Title: {result['title']}")
    print(f"Sources found: {len(result.get('sources', []))}")
    print(f"Draft created: {len(result.get('draft', ''))} chars")
    print(f"Published to: {result.get('output_path', 'N/A')}")

    print("\n" + "=" * 60)
    print("HOW MCP WAS USED:")
    print("=" * 60)
    print("• web_search_mcp() attempted to use MCP fetch server")
    print("• web_fetch_mcp() attempted to use MCP fetch server")
    print("• If MCP servers were available, they were used")
    print("• If not, custom implementations were used as fallback")
    print("• Check the logs above for 'Used MCP tool' messages")
    print("=" * 60)


if __name__ == "__main__":
    demo_mcp_workflow()
