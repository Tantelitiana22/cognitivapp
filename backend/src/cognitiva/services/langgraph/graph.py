"""Graph construction and main entry point for the research workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, StateGraph

from cognitiva.services.langgraph.nodes import (
    draft_node,
    final_node,
    prepare_state,
    publish_node,
    research_node,
)
from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.langgraph.tools import create_chat_model

# Load environment variables from .env file at module import time
_current_file = Path(__file__).resolve()
_backend_dir = _current_file.parent.parent.parent.parent.parent
_env_file = _backend_dir / ".env"
if _env_file.exists():
    load_dotenv(_env_file)


def build_graph(chat_model: Optional[BaseChatModel] = None) -> Any:
    """Build and compile the research workflow graph.

    Args:
        chat_model: Optional chat model to use. If not provided, creates one using create_chat_model().

    Returns:
        Compiled LangGraph workflow.
    """
    # Create the chat model once for the graph if not provided
    if chat_model is None:
        chat_model = create_chat_model()

    graph = StateGraph(ResearchState)
    graph.add_node("prepare", prepare_state)
    graph.add_node("research", research_node)
    graph.add_node("draft", draft_node(chat_model))
    graph.add_node("publish", publish_node)
    graph.add_node("final", final_node)

    graph.set_entry_point("prepare")
    graph.add_edge("prepare", "research")
    graph.add_edge("research", "draft")
    graph.add_edge("draft", "publish")
    graph.add_edge("publish", "final")
    graph.add_edge("final", END)

    return graph.compile()


# Graph instance - built lazily on first use
_GRAPH = None


def get_graph():
    """Get or build the graph instance (lazy initialization)."""
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH


def handle_message(
    message: str, context: Dict[str, Any] | None, graph: Optional[Any] = None
) -> str:
    """
    Main entry point for processing a research message.

    Args:
        message: The user's research request
        context: Optional context with configuration:
            - query: Custom search query (defaults to message)
            - output_format: 'markdown' or 'pdf' (default: 'markdown')
            - title: Document title (default: 'Cognitiva IT Brief')
            - max_sources: Number of sources to fetch (default: 3)
            - audience: Target audience (default: 'technical stakeholders')
            - tone: Writing tone (default: 'clear and pragmatic')
            - publish: Whether to publish to file (default: True)
        graph: Optional compiled graph to use. If not provided, uses the default _GRAPH.

    Returns:
        Generated markdown report with optional publish information
    """
    normalized_context = context or {}
    state: ResearchState = {
        "message": message,
        "context": normalized_context,
        "query": normalized_context.get("query", message),
        "output_format": normalized_context.get("output_format", "markdown"),
        "title": normalized_context.get("title", "Cognitiva IT Brief"),
        "max_sources": int(normalized_context.get("max_sources", 3)),
    }
    # Use injected graph or lazy-loaded default graph
    target_graph = graph if graph is not None else get_graph()
    result = target_graph.invoke(state)
    return result.get("final_output", result.get("markdown", ""))


def main() -> None:
    """Run demo examples of the research workflow."""
    import os

    print(f"Using LLM Provider: {os.getenv('LLM_PROVIDER', 'openai')}")
    print(f"Environment file: {_env_file}")
    print()

    # Example 1: Basic usage with just a message
    print("=== Example 1: Basic Research ===")
    result = handle_message(
        message="What are the best practices for FastAPI dependency injection?",
        context=None,
    )
    print(result[:500])  # Print first 500 chars
    print("\n")

    # Example 2: Custom configuration
    print("=== Example 2: Custom Configuration ===")
    result = handle_message(
        message="Explain microservices architecture patterns",
        context={
            "title": "Microservices Guide",
            "output_format": "markdown",
            "max_sources": 5,
            "audience": "software architects",
            "tone": "technical and detailed",
            "publish": False,  # Don't publish to file
        },
    )
    print(result[:500])
    print("\n")

    # Example 3: Custom search query
    print("=== Example 3: Custom Search Query ===")
    result = handle_message(
        message="I need information about GraphQL",
        context={
            "query": "GraphQL best practices tutorials 2024",
            "max_sources": 3,
            "title": "GraphQL Research",
        },
    )
    print(result[:500])


if __name__ == "__main__":
    main()
