"""Tests for langgraph tools module."""

import os
from unittest.mock import MagicMock, Mock

import httpx
import pytest
from langchain_core.messages import AIMessage
from pytest_mock import MockerFixture

from cognitiva.services.langgraph.tools import (
    call_llm,
    create_chat_model,
    strip_html,
    web_fetch,
    web_search,
)


class TestStripHtml:
    """Tests for strip_html function."""

    def test_strip_simple_html(self):
        # Given: Simple HTML with tags
        html = "<p>Hello <b>world</b>!</p>"

        # When: Stripping HTML
        result = strip_html(html)

        # Then: Should return plain text
        assert result == "Hello world !"

    def test_strip_nested_html(self):
        # Given: Nested HTML structure
        html = "<div><p>Para 1</p><p>Para 2</p></div>"

        # When: Stripping HTML
        result = strip_html(html)

        # Then: Should return concatenated text
        assert result == "Para 1 Para 2"

    def test_strip_html_with_newlines(self):
        # Given: HTML with multiple newlines
        html = "<p>Line 1\n\n\nLine 2</p>"

        # When: Stripping HTML
        result = strip_html(html)

        # Then: Should normalize whitespace
        assert result == "Line 1 Line 2"

    def test_strip_empty_html(self):
        # Given: Empty HTML string
        html = ""

        # When: Stripping HTML
        result = strip_html(html)

        # Then: Should return empty string
        assert result == ""

    def test_strip_html_with_multiple_spaces(self):
        # Given: HTML with excessive spaces
        html = "<p>Too    many     spaces</p>"

        # When: Stripping HTML
        result = strip_html(html)

        # Then: Should normalize spaces
        assert result == "Too many spaces"


class TestWebSearch:
    """Tests for web_search function."""

    def test_web_search_success(self, mocker: MockerFixture):
        # Given: Mocked HTTP client returning search results
        mock_html = """
        <a class="result__a" href="https://example.com/page1">First Result</a>
        <a class="result__a" href="https://example.com/page2">Second Result</a>
        <a class="result__a" href="https://example.com/page3">Third Result</a>
        """
        mock_response = Mock()
        mock_response.text = mock_html
        mock_response.raise_for_status = Mock()

        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.return_value = mock_response

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When: Searching the web
        results = web_search("test query", max_results=3)

        # Then: Should return parsed search results
        assert len(results) == 3
        assert results[0]["title"] == "First Result"
        assert results[0]["url"] == "https://example.com/page1"
        assert results[1]["url"] == "https://example.com/page2"

    def test_web_search_filters_invalid_urls(self, mocker: MockerFixture):
        # Given: Search results with mixed valid and invalid URLs
        mock_html = """
        <a class="result__a" href="https://valid.com">Valid</a>
        <a class="result__a" href="javascript:void(0)">Invalid Scheme</a>
        <a class="result__a" href="https://valid2.com">Valid2</a>
        """
        mock_response = Mock()
        mock_response.text = mock_html
        mock_response.raise_for_status = Mock()

        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.return_value = mock_response

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When: Searching the web
        results = web_search("test", max_results=5)

        # Then: Should filter out invalid URLs
        assert len(results) == 2
        assert all(r["url"].startswith("http") for r in results)

    def test_web_search_respects_max_results(self, mocker: MockerFixture):
        # Given: More search results than requested
        mock_html = """
        <a class="result__a" href="https://example.com/1">Result 1</a>
        <a class="result__a" href="https://example.com/2">Result 2</a>
        <a class="result__a" href="https://example.com/3">Result 3</a>
        <a class="result__a" href="https://example.com/4">Result 4</a>
        <a class="result__a" href="https://example.com/5">Result 5</a>
        """
        mock_response = Mock()
        mock_response.text = mock_html
        mock_response.raise_for_status = Mock()

        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.return_value = mock_response

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When: Searching with max_results limit
        results = web_search("test", max_results=2)

        # Then: Should only return requested number of results
        assert len(results) == 2

    def test_web_search_handles_http_error(self, mocker: MockerFixture):
        # Given: HTTP client that raises an error
        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.side_effect = httpx.HTTPError(
            "Connection failed"
        )

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When/Then: Searching should raise HTTPError
        with pytest.raises(httpx.HTTPError):
            web_search("test query")


class TestWebFetch:
    """Tests for web_fetch function."""

    def test_web_fetch_success(self, mocker: MockerFixture):
        # Given: Mocked HTTP client returning HTML content
        mock_html = "<html><body><p>Test content here</p></body></html>"
        mock_response = Mock()
        mock_response.text = mock_html
        mock_response.raise_for_status = Mock()

        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.return_value = mock_response

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When: Fetching web content
        result = web_fetch("https://example.com")

        # Then: Should return stripped text content
        assert "Test content here" in result

    def test_web_fetch_respects_max_chars(self, mocker: MockerFixture):
        # Given: Large HTML content exceeding max_chars limit
        mock_html = "<p>" + ("x" * 5000) + "</p>"
        mock_response = Mock()
        mock_response.text = mock_html
        mock_response.raise_for_status = Mock()

        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.return_value = mock_response

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When: Fetching with max_chars limit
        result = web_fetch("https://example.com", max_chars=100)

        # Then: Should truncate to max_chars
        assert len(result) == 100

    def test_web_fetch_handles_http_error(self, mocker: MockerFixture):
        # Given: HTTP client that raises an error
        mock_client = MagicMock()
        mock_client.__enter__.return_value.get.side_effect = httpx.HTTPError(
            "Network error"
        )

        mocker.patch(
            "cognitiva.services.langgraph.tools.httpx.Client", return_value=mock_client
        )

        # When/Then: Fetching should raise HTTPError
        with pytest.raises(httpx.HTTPError):
            web_fetch("https://example.com")


class TestCreateChatModel:
    """Tests for create_chat_model factory function."""

    def test_create_openai_model(self, mocker: MockerFixture):
        from langchain_openai import ChatOpenAI

        # Given: Environment configured for OpenAI
        mocker.patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "openai",
                "OPENAI_API_KEY": "test-key",
                "OPENAI_MODEL": "gpt-4",
            },
        )

        mock_instance = mocker.MagicMock(spec=ChatOpenAI)
        mock_chat_openai = mocker.patch(
            "cognitiva.services.langgraph.tools.ChatOpenAI", return_value=mock_instance
        )

        # When: Creating a chat model
        result = create_chat_model()

        # Then: Should create OpenAI model
        mock_chat_openai.assert_called_once()
        assert result == mock_instance

    def test_create_groq_model(self, mocker: MockerFixture):
        from langchain_groq import ChatGroq

        # Given: Environment configured for Groq
        mocker.patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "groq",
                "GROQ_API_KEY": "test-key",
                "GROQ_MODEL": "llama-3.3-70b-versatile",
            },
        )

        mock_instance = mocker.MagicMock(spec=ChatGroq)
        mock_chat_groq = mocker.patch(
            "cognitiva.services.langgraph.tools.ChatGroq", return_value=mock_instance
        )

        # When: Creating a chat model
        result = create_chat_model()

        # Then: Should create Groq model
        mock_chat_groq.assert_called_once()
        assert result == mock_instance

    def test_create_ollama_model(self, mocker: MockerFixture):
        from langchain_ollama import ChatOllama

        # Given: Environment configured for Ollama
        mocker.patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "ollama",
                "OLLAMA_BASE_URL": "http://localhost:11434",
                "OLLAMA_MODEL": "llama3.2",
            },
        )

        mock_instance = mocker.MagicMock(spec=ChatOllama)
        mock_chat_ollama = mocker.patch(
            "cognitiva.services.langgraph.tools.ChatOllama", return_value=mock_instance
        )

        # When: Creating a chat model
        result = create_chat_model()

        # Then: Should create Ollama model
        mock_chat_ollama.assert_called_once()
        assert result == mock_instance

    def test_openai_missing_api_key(self, mocker: MockerFixture):
        # Given: OpenAI provider without API key
        mocker.patch.dict(os.environ, {"LLM_PROVIDER": "openai"}, clear=True)

        # When/Then: Should raise RuntimeError
        with pytest.raises(RuntimeError, match="Missing OPENAI_API_KEY"):
            create_chat_model()

    def test_groq_missing_api_key(self, mocker: MockerFixture):
        # Given: Groq provider without API key
        mocker.patch.dict(os.environ, {"LLM_PROVIDER": "groq"}, clear=True)

        # When/Then: Should raise RuntimeError
        with pytest.raises(RuntimeError, match="Missing GROQ_API_KEY"):
            create_chat_model()

    def test_unsupported_provider(self, mocker: MockerFixture):
        # Given: Unsupported LLM provider
        mocker.patch.dict(os.environ, {"LLM_PROVIDER": "unsupported"}, clear=True)

        # When/Then: Should raise ValueError
        with pytest.raises(ValueError, match="Unsupported LLM_PROVIDER"):
            create_chat_model()


class TestCallLlm:
    """Tests for call_llm function."""

    def test_call_llm_with_system_and_user_messages(self):
        # Given: Mock model and messages with system and user roles
        mock_model = Mock()
        mock_model.invoke.return_value = AIMessage(content="Test response")

        messages = [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hello"},
        ]

        # When: Calling the LLM
        result = call_llm(mock_model, messages)

        # Then: Should return response content
        assert result == "Test response"
        mock_model.invoke.assert_called_once()

    def test_call_llm_with_user_message_only(self):
        # Given: Mock model and user message only
        mock_model = Mock()
        mock_model.invoke.return_value = AIMessage(content="Answer")

        messages = [{"role": "user", "content": "Question?"}]

        # When: Calling the LLM
        result = call_llm(mock_model, messages)

        # Then: Should return response content
        assert result == "Answer"

    def test_call_llm_handles_list_content(self):
        # Given: Mock model that returns list content
        mock_model = Mock()
        mock_response = Mock()
        mock_response.content = ["Part 1", "Part 2"]
        mock_model.invoke.return_value = mock_response

        messages = [{"role": "user", "content": "Test"}]

        # When: Calling the LLM
        result = call_llm(mock_model, messages)

        # Then: Should concatenate list items
        assert result == "Part 1 Part 2"
