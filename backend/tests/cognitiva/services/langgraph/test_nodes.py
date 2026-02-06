"""Tests for langgraph nodes module."""

from unittest.mock import Mock

from pytest_mock import MockerFixture

from cognitiva.services.langgraph.nodes import (
    draft_node,
    final_node,
    normalize_context,
    prepare_state,
    publish_node,
    research_node,
)
from cognitiva.services.langgraph.states import ResearchState


class TestNormalizeContext:
    """Tests for normalize_context function."""

    def test_normalize_none_context(self):
        # Given: A None context
        context = None

        # When: Normalizing the context
        result = normalize_context(context)

        # Then: Should return empty dict
        assert result == {}

    def test_normalize_empty_dict(self):
        # Given: An empty dict context
        context = {}

        # When: Normalizing the context
        result = normalize_context(context)

        # Then: Should return empty dict
        assert result == {}

    def test_normalize_valid_context(self):
        # Given: A valid context with data
        context = {"key": "value", "number": 42}

        # When: Normalizing the context
        result = normalize_context(context)

        # Then: Should return the same dict
        assert result == {"key": "value", "number": 42}


class TestPrepareState:
    """Tests for prepare_state function."""

    def test_prepare_state_minimal(self):
        # Given: A minimal state with no custom context
        state: ResearchState = {
            "message": "Test message",
            "context": {},
            "query": "",
            "output_format": "",
            "title": "",
            "max_sources": 0,
        }

        # When: Preparing the state
        result = prepare_state(state)

        # Then: Should apply default values
        assert result["query"] == "Test message"
        assert result["output_format"] == "markdown"
        assert result["title"] == "Cognitiva IT Brief"
        assert result["max_sources"] == 3

    def test_prepare_state_with_custom_context(self):
        # Given: A state with custom context values
        state: ResearchState = {
            "message": "Test message",
            "context": {
                "query": "Custom query",
                "output_format": "pdf",
                "title": "Custom Title",
                "max_sources": 5,
            },
            "query": "",
            "output_format": "",
            "title": "",
            "max_sources": 0,
        }

        # When: Preparing the state
        result = prepare_state(state)

        # Then: Should use custom values from context
        assert result["query"] == "Custom query"
        assert result["output_format"] == "pdf"
        assert result["title"] == "Custom Title"
        assert result["max_sources"] == 5

    def test_prepare_state_invalid_output_format(self):
        # Given: A state with an invalid output format
        state: ResearchState = {
            "message": "Test",
            "context": {"output_format": "invalid"},
            "query": "",
            "output_format": "",
            "title": "",
            "max_sources": 0,
        }

        # When: Preparing the state
        result = prepare_state(state)

        # Then: Should fallback to default markdown format
        assert result["output_format"] == "markdown"

    def test_prepare_state_normalizes_context(self):
        # Given: A state with None context
        state: ResearchState = {
            "message": "Test",
            "context": None,  # type: ignore
            "query": "",
            "output_format": "",
            "title": "",
            "max_sources": 0,
        }

        # When: Preparing the state
        result = prepare_state(state)

        # Then: Should normalize context to empty dict
        assert result["context"] == {}


class TestResearchNode:
    """Tests for research_node function."""

    def test_research_node_success(self, mocker: MockerFixture):
        # Given: Mocked web search and fetch functions with successful responses
        mock_web_search = mocker.patch("cognitiva.services.langgraph.nodes.web_search")
        mock_web_fetch = mocker.patch("cognitiva.services.langgraph.nodes.web_fetch")

        mock_web_search.return_value = [
            {"title": "Result 1", "url": "https://example.com/1"},
            {"title": "Result 2", "url": "https://example.com/2"},
        ]
        mock_web_fetch.side_effect = ["Content 1", "Content 2"]

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test query",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 2,
        }

        # When: Running the research node
        result = research_node(state)

        # Then: Should return sources with fetched content
        sources = result.get("sources", [])
        assert len(sources) == 2
        assert sources[0]["title"] == "Result 1"
        assert sources[0]["snippet"] == "Content 1"
        assert sources[1]["snippet"] == "Content 2"

    def test_research_node_search_error(self, mocker: MockerFixture):
        # Given: A web search that raises an exception
        mock_web_search = mocker.patch("cognitiva.services.langgraph.nodes.web_search")
        mock_web_search.side_effect = Exception("Search failed")

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test query",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
        }

        # When: Running the research node
        result = research_node(state)

        # Then: Should return error as a source
        sources = result.get("sources", [])
        assert len(sources) == 1
        assert sources[0]["title"] == "Search error"
        assert "Search failed" in sources[0]["snippet"]

    def test_research_node_fetch_error(self, mocker: MockerFixture):
        # Given: Web search succeeds but fetch fails
        mock_web_search = mocker.patch("cognitiva.services.langgraph.nodes.web_search")
        mock_web_fetch = mocker.patch("cognitiva.services.langgraph.nodes.web_fetch")

        mock_web_search.return_value = [
            {"title": "Result 1", "url": "https://example.com/1"}
        ]
        mock_web_fetch.side_effect = Exception("Fetch failed")

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test query",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 1,
        }

        # When: Running the research node
        result = research_node(state)

        # Then: Should return source with error message in snippet
        sources = result.get("sources", [])
        assert len(sources) == 1
        assert "Unable to fetch content" in sources[0]["snippet"]


class TestDraftNode:
    """Tests for draft_node function."""

    def test_draft_node_creates_markdown(self, mocker: MockerFixture):
        # Given: A mock chat model and call_llm that returns markdown
        mock_chat_model = Mock()
        mock_call_llm = mocker.patch("cognitiva.services.langgraph.nodes.call_llm")
        mock_call_llm.return_value = "# Test Report\n\nContent here"

        draft_fn = draft_node(mock_chat_model)

        state: ResearchState = {
            "message": "Test message",
            "context": {"audience": "developers", "tone": "technical"},
            "query": "test query",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "sources": [
                {"title": "Source 1", "url": "https://example.com", "snippet": "Info"}
            ],
        }

        # When: Running the draft node
        result = draft_fn(state)

        # Then: Should generate markdown and call LLM once
        assert result.get("markdown") == "# Test Report\n\nContent here"
        mock_call_llm.assert_called_once()

    def test_draft_node_uses_default_audience_tone(self, mocker: MockerFixture):
        # Given: A draft node with no audience/tone in context
        mock_chat_model = Mock()
        mock_call_llm = mocker.patch("cognitiva.services.langgraph.nodes.call_llm")
        mock_call_llm.return_value = "Report content"

        draft_fn = draft_node(mock_chat_model)

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
        }

        # When: Running the draft node
        result = draft_fn(state)

        # Then: Should call LLM and set markdown with chat model
        assert mock_call_llm.called
        assert result.get("markdown") == "Report content"
        assert mock_call_llm.call_args[0][0] == mock_chat_model


class TestPublishNode:
    """Tests for publish_node function."""

    def test_publish_node_success(self, mocker: MockerFixture):
        # Given: A mocked publish_content that returns success
        mock_publish = mocker.patch(
            "cognitiva.services.langgraph.nodes.publish_content"
        )
        mock_publish.return_value = {"path": "/tmp/output.md", "format": "markdown"}

        state: ResearchState = {
            "message": "Test",
            "context": {"publish": True},
            "query": "test",
            "output_format": "markdown",
            "title": "Test Title",
            "max_sources": 3,
            "markdown": "# Content",
        }

        # When: Running the publish node
        result = publish_node(state)

        # Then: Should publish content and update state
        assert result.get("publish_path") == "/tmp/output.md"
        assert result.get("publish_format") == "markdown"
        mock_publish.assert_called_once_with(
            title="Test Title", content="# Content", format="markdown"
        )

    def test_publish_node_skips_when_disabled(self, mocker: MockerFixture):
        # Given: A state with publish disabled
        mock_publish = mocker.patch(
            "cognitiva.services.langgraph.nodes.publish_content"
        )

        state: ResearchState = {
            "message": "Test",
            "context": {"publish": False},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "markdown": "# Content",
        }

        # When: Running the publish node
        result = publish_node(state)

        # Then: Should skip publishing
        assert "publish_path" not in result
        mock_publish.assert_not_called()

    def test_publish_node_skips_when_no_markdown(self, mocker: MockerFixture):
        # Given: A state without markdown content
        mock_publish = mocker.patch(
            "cognitiva.services.langgraph.nodes.publish_content"
        )

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
        }

        # When: Running the publish node
        publish_node(state)

        # Then: Should skip publishing
        mock_publish.assert_not_called()

    def test_publish_node_handles_error(self, mocker: MockerFixture):
        # Given: A publish_content that raises an exception
        mock_publish = mocker.patch(
            "cognitiva.services.langgraph.nodes.publish_content"
        )
        mock_publish.side_effect = Exception("Publish failed")

        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "markdown": "# Content",
        }

        # When: Running the publish node
        result = publish_node(state)

        # Then: Should capture error in state
        assert result.get("publish_error") == "Publish failed"


class TestFinalNode:
    """Tests for final_node function."""

    def test_final_node_with_publish_success(self):
        # Given: A state with successful publish information
        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "markdown": "# Report",
            "publish_path": "/tmp/output.md",
            "publish_format": "markdown",
        }

        # When: Running the final node
        result = final_node(state)

        # Then: Should include markdown and publish info in final output
        final_output = result.get("final_output", "")
        assert "# Report" in final_output
        assert "Saved markdown to /tmp/output.md" in final_output

    def test_final_node_with_publish_error(self):
        # Given: A state with a publish error
        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "markdown": "# Report",
            "publish_error": "Failed to save",
        }

        # When: Running the final node
        result = final_node(state)

        # Then: Should include markdown and error info in final output
        final_output = result.get("final_output", "")
        assert "# Report" in final_output
        assert "Publish error: Failed to save" in final_output

    def test_final_node_without_publish(self):
        # Given: A state without publish information
        state: ResearchState = {
            "message": "Test",
            "context": {},
            "query": "test",
            "output_format": "markdown",
            "title": "Test",
            "max_sources": 3,
            "markdown": "# Report Only",
        }

        # When: Running the final node
        result = final_node(state)

        # Then: Should only include markdown in final output
        assert result.get("final_output") == "# Report Only"
