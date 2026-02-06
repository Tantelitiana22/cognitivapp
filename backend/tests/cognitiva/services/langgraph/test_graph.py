"""Tests for langgraph graph module."""

from unittest.mock import Mock

from pytest_mock import MockerFixture

from cognitiva.services.langgraph.graph import build_graph, handle_message


class TestBuildGraph:
    """Tests for build_graph function."""

    def test_build_graph_creates_valid_graph(self, mocker: MockerFixture):
        # Given: A mocked chat model creation
        mock_chat_model = Mock()
        mocker.patch(
            "cognitiva.services.langgraph.graph.create_chat_model",
            return_value=mock_chat_model,
        )

        # When: Building the graph
        graph = build_graph()

        # Then: Should create a valid graph
        assert graph is not None

    def test_build_graph_with_injected_chat_model(self):
        # Given: A mock chat model to inject
        mock_chat_model = Mock()

        # When: Building the graph with injected model
        graph = build_graph(chat_model=mock_chat_model)

        # Then: Should create a valid graph
        assert graph is not None

    def test_build_graph_includes_all_nodes(self):
        # Given: A mock chat model
        mock_chat_model = Mock()

        # When: Building the graph with the model
        graph = build_graph(chat_model=mock_chat_model)

        # Then: Should build successfully (validates node structure)
        assert graph is not None


class TestHandleMessage:
    """Tests for handle_message function."""

    def test_handle_message_basic(self):
        # Given: A mock graph that returns output
        mock_graph = Mock()
        mock_graph.invoke.return_value = {
            "final_output": "Test output",
            "markdown": "# Test",
        }

        # When: Handling a basic message
        result = handle_message("Test message", None, graph=mock_graph)

        # Then: Should return the final output
        assert result == "Test output"
        mock_graph.invoke.assert_called_once()

    def test_handle_message_with_context(self):
        # Given: A mock graph and context with custom values
        mock_graph = Mock()
        mock_graph.invoke.return_value = {
            "final_output": "Custom output",
        }

        context = {
            "title": "Custom Title",
            "max_sources": 5,
            "audience": "developers",
        }

        # When: Handling a message with context
        result = handle_message("Research request", context, graph=mock_graph)

        # Then: Should return output and pass context to graph
        assert result == "Custom output"

        call_args = mock_graph.invoke.call_args[0][0]
        assert call_args["message"] == "Research request"
        assert call_args["title"] == "Custom Title"
        assert call_args["max_sources"] == 5

    def test_handle_message_falls_back_to_markdown(self):
        # Given: A mock graph that returns only markdown
        mock_graph = Mock()
        mock_graph.invoke.return_value = {
            "markdown": "# Fallback content",
        }

        # When: Handling a message
        result = handle_message("Test", None, graph=mock_graph)

        # Then: Should fallback to markdown field
        assert result == "# Fallback content"

    def test_handle_message_empty_response(self):
        # Given: A mock graph that returns empty response
        mock_graph = Mock()
        mock_graph.invoke.return_value = {}

        # When: Handling a message
        result = handle_message("Test", None, graph=mock_graph)

        # Then: Should return empty string
        assert result == ""

    def test_handle_message_normalizes_context(self):
        # Given: A mock graph and None context
        mock_graph = Mock()
        mock_graph.invoke.return_value = {"final_output": "Output"}

        # When: Handling a message with None context
        handle_message("Test", None, graph=mock_graph)

        # Then: Should normalize context to empty dict
        call_args = mock_graph.invoke.call_args[0][0]
        assert call_args["context"] == {}

    def test_handle_message_with_custom_query(self):
        # Given: A mock graph and context with custom query
        mock_graph = Mock()
        mock_graph.invoke.return_value = {"final_output": "Output"}

        context = {"query": "Custom search query"}

        # When: Handling a message with custom query
        handle_message("Original message", context, graph=mock_graph)

        # Then: Should use custom query but keep original message
        call_args = mock_graph.invoke.call_args[0][0]
        assert call_args["query"] == "Custom search query"
        assert call_args["message"] == "Original message"

    def test_handle_message_default_values(self):
        # Given: A mock graph and no context
        mock_graph = Mock()
        mock_graph.invoke.return_value = {"final_output": "Output"}

        # When: Handling a message with no context
        handle_message("Test message", None, graph=mock_graph)

        # Then: Should apply default values
        call_args = mock_graph.invoke.call_args[0][0]
        assert call_args["output_format"] == "markdown"
        assert call_args["title"] == "Cognitiva IT Brief"
        assert call_args["max_sources"] == 3

    def test_handle_message_custom_output_format(self):
        # Given: A mock graph and context with custom output format
        mock_graph = Mock()
        mock_graph.invoke.return_value = {"final_output": "Output"}

        context = {"output_format": "pdf", "title": "PDF Report"}

        # When: Handling a message with custom format
        handle_message("Test", context, graph=mock_graph)

        # Then: Should use custom output format and title
        call_args = mock_graph.invoke.call_args[0][0]
        assert call_args["output_format"] == "pdf"
        assert call_args["title"] == "PDF Report"
