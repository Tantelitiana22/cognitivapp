"""Graph node functions for the research workflow."""

from __future__ import annotations

import json
from typing import Any, Dict, List

from langchain_core.language_models.chat_models import BaseChatModel

from cognitiva.services.langgraph.states import ResearchState
from cognitiva.services.langgraph.tools import call_llm, web_fetch, web_search
from cognitiva.services.publish_service import publish_content


def normalize_context(context: Dict[str, Any] | None) -> Dict[str, Any]:
    """Normalize context to ensure it's always a dict."""
    if not context:
        return {}
    return dict(context)


def prepare_state(state: ResearchState) -> ResearchState:
    """Prepare and validate the initial state from user input."""
    context = normalize_context(state.get("context"))
    output_format = context.get("output_format", "markdown")
    if output_format not in {"markdown", "pdf"}:
        output_format = "markdown"

    title = context.get("title") or "Cognitiva IT Brief"
    max_sources = int(context.get("max_sources", 3))
    query = context.get("query") or state["message"]

    state.update(
        {
            "context": context,
            "output_format": output_format,
            "title": title,
            "max_sources": max_sources,
            "query": query,
        }
    )
    return state


def research_node(state: ResearchState) -> ResearchState:
    """Perform web research by searching and fetching content."""
    query = state["query"]
    max_sources = state["max_sources"]

    sources: List[Dict[str, str]] = []
    try:
        results = web_search(query, max_results=max_sources)
    except Exception as exc:
        state["sources"] = [
            {
                "title": "Search error",
                "url": "",
                "snippet": f"Search failed: {exc}",
            }
        ]
        return state

    for result in results:
        snippet = ""
        try:
            snippet = web_fetch(result["url"])
        except Exception:
            snippet = "Unable to fetch content for this source."
        sources.append({**result, "snippet": snippet})

    state["sources"] = sources
    return state


def draft_node(chat_model: BaseChatModel) -> Any:
    """Create a draft node function with the given chat model."""

    def _draft(state: ResearchState) -> ResearchState:
        """Generate a markdown report based on research sources."""
        context = state["context"]
        audience = context.get("audience", "technical stakeholders")
        tone = context.get("tone", "clear and pragmatic")
        sources = state.get("sources", [])

        sources_blob = json.dumps(sources, indent=2)
        system_prompt = (
            "You are a senior IT specialist (software engineer, data specialist, "
            "software architect, data architect). Produce a concise, well-structured "
            "markdown report."
        )
        user_prompt = f"""User request: {state["message"]}

Audience: {audience}
Tone: {tone}

Research sources (title, url, snippet):
{sources_blob}

Instructions:
- Use markdown headings and bullet points.
- Include sections: Summary, Key Findings, Architecture Considerations, Risks, Recommendations, References.
- In References, list the URLs used.
"""

        markdown = call_llm(
            chat_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        state["markdown"] = markdown
        return state

    return _draft


def publish_node(state: ResearchState) -> ResearchState:
    """Publish the generated content to a file."""
    context = state["context"]
    publish = context.get("publish", True)
    if not publish:
        return state

    markdown = state.get("markdown")
    if not markdown:
        return state

    output_format = state["output_format"]
    try:
        result = publish_content(
            title=state["title"],
            content=markdown,
            format=output_format,
        )
        state["publish_path"] = result["path"]
        state["publish_format"] = result["format"]
    except Exception as exc:
        state["publish_error"] = str(exc)
    return state


def final_node(state: ResearchState) -> ResearchState:
    """Finalize the output with publish information."""
    markdown = state.get("markdown", "")
    if state.get("publish_path"):
        markdown += f"\n\n---\nSaved {state.get('publish_format')} to {state.get('publish_path')}."
    elif state.get("publish_error"):
        markdown += f"\n\n---\nPublish error: {state.get('publish_error')}"

    state["final_output"] = markdown
    return state
