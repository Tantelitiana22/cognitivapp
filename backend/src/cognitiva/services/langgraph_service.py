"""
Legacy module for backwards compatibility.

This module re-exports handle_message from the langgraph package.
New code should import directly from cognitiva.services.langgraph.
"""

from cognitiva.services.langgraph import handle_message

__all__ = ["handle_message"]
