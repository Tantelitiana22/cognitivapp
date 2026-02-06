"""Utility tools for research: web search, HTML parsing, and LLM interaction."""

from __future__ import annotations

import os
import re
from html.parser import HTMLParser
from typing import Dict, List
from urllib.parse import quote_plus, urlparse

import httpx
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from pydantic import SecretStr


class _HTMLStripper(HTMLParser):
    """HTML parser that extracts plain text."""

    def __init__(self) -> None:
        super().__init__()
        self._chunks: List[str] = []

    def handle_data(self, data: str) -> None:
        if data:
            self._chunks.append(data)

    def get_text(self) -> str:
        return " ".join(chunk.strip() for chunk in self._chunks if chunk.strip())


def strip_html(raw_html: str) -> str:
    """Strip HTML tags and normalize whitespace."""
    stripper = _HTMLStripper()
    stripper.feed(raw_html)
    text = stripper.get_text()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def web_search(query: str, max_results: int = 3) -> List[Dict[str, str]]:
    """Search DuckDuckGo and return a list of results with title and URL."""
    url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    headers = {"User-Agent": "CognitivaBot/1.0"}
    with httpx.Client(timeout=15.0, headers=headers, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        html = response.text

    pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]+href="(?P<href>[^"]+)"[^>]*>(?P<title>.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    results: List[Dict[str, str]] = []
    for match in pattern.finditer(html):
        href = strip_html(match.group("href"))
        title = strip_html(match.group("title"))
        if not href or not title:
            continue
        parsed = urlparse(href)
        if parsed.scheme not in {"http", "https"}:
            continue
        results.append({"title": title, "url": href})
        if len(results) >= max_results:
            break
    return results


def web_fetch(url: str, max_chars: int = 1800) -> str:
    """Fetch webpage content and return stripped text up to max_chars."""
    headers = {"User-Agent": "CognitivaBot/1.0"}
    with httpx.Client(timeout=15.0, headers=headers, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        text = strip_html(response.text)
    return text[:max_chars]


def create_chat_model() -> BaseChatModel:
    """Factory function to create chat model based on LLM_PROVIDER env var."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.2"))

    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("Missing OPENAI_API_KEY for OpenAI provider.")
        model = ChatOpenAI(
            api_key=SecretStr(api_key),
            base_url=os.getenv("OPENAI_BASE_URL"),
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=temperature,
        )
    elif provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Missing GROQ_API_KEY for Groq provider.")
        model = ChatGroq(
            api_key=SecretStr(api_key),
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=temperature,
        )
    elif provider == "ollama":
        model = ChatOllama(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            temperature=temperature,
        )
    else:
        raise ValueError(
            f"Unsupported LLM_PROVIDER: {provider}. Use 'openai', 'groq', or 'ollama'."
        )

    # Validate that the model is a BaseChatModel
    if not isinstance(model, BaseChatModel):
        raise TypeError(
            f"Factory returned {type(model).__name__}, expected BaseChatModel subclass."
        )

    return model


def call_llm(chat_model: BaseChatModel, messages: List[Dict[str, str]]) -> str:
    """Call the LLM with the given messages."""
    # Convert dict messages to LangChain message objects
    lc_messages = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "system":
            lc_messages.append(SystemMessage(content=content))
        else:
            lc_messages.append(HumanMessage(content=content))

    response = chat_model.invoke(lc_messages)
    # Response content is always a string for chat models
    content = response.content
    if isinstance(content, list):
        # Handle edge case where content might be a list
        return " ".join(str(item) for item in content)
    return str(content)
