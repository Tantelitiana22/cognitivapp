"""State definitions for the research graph."""

from typing import Any, Dict, List, TypedDict


class _RequiredResearchState(TypedDict):
    """Required fields that are always present in the state."""

    message: str
    context: Dict[str, Any]
    query: str
    output_format: str
    title: str
    max_sources: int


class ResearchState(_RequiredResearchState, total=False):
    """Complete state with optional fields for research workflow."""

    sources: List[Dict[str, str]]
    markdown: str
    publish_path: str
    publish_format: str
    publish_error: str
    final_output: str
