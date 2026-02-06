"""
LangGraph-based research workflow service.

This package provides a modular research workflow that:
1. Searches the web for relevant information
2. Fetches and processes content from sources
3. Generates a structured markdown report using an LLM
4. Optionally publishes the report to a file

Entry point:
    handle_message(message, context) -> str
"""

from cognitiva.services.langgraph.graph import handle_message

__all__ = ["handle_message"]
