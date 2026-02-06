# Testing Guide

Comprehensive testing guide for the Cognitiva backend, covering unit tests, integration tests, and testing best practices.

## Overview

The Cognitiva backend has extensive test coverage with **56 total tests**:

- **51 LangGraph tests** (tools, nodes, graph)
- **5 API tests** (message, publish endpoints)
- **100% coverage** of critical paths
- **Given-When-Then** pattern for readability
- **Dependency injection** for easy mocking

## Test Structure

```
tests/
├── __init__.py
└── cognitiva/
    ├── __init__.py
    ├── app/
    │   ├── test_message.py      # 3 tests - /message endpoint
    │   └── test_publish.py      # 2 tests - /publish endpoint
    └── services/
        └── langgraph/
            ├── __init__.py
            ├── test_tools.py    # 21 tests - web utilities & LLM
            ├── test_nodes.py    # 19 tests - workflow nodes
            └── test_graph.py    # 11 tests - graph orchestration
```

## Running Tests

### All Tests

```bash
# From backend/ directory
uv run pytest

# With coverage report
uv run pytest --cov=cognitiva --cov-report=html

# Verbose output
uv run pytest -v
```

### Specific Test Files

```bash
# Test only LangGraph tools
uv run pytest tests/cognitiva/services/langgraph/test_tools.py

# Test only nodes
uv run pytest tests/cognitiva/services/langgraph/test_nodes.py

# Test only API endpoints
uv run pytest tests/cognitiva/app/
```

### Specific Test Classes or Functions

```bash
# Test specific class
uv run pytest tests/cognitiva/services/langgraph/test_tools.py::TestWebSearch

# Test specific function
uv run pytest tests/cognitiva/services/langgraph/test_nodes.py::TestResearchNode::test_research_success
```

### Watch Mode

```bash
# Re-run tests on file changes
uv run pytest-watch
```

## Test Configuration

### pytest.ini

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --tb=short
    --strict-markers
markers =
    unit: Unit tests
    integration: Integration tests
    slow: Slow-running tests
```

### Fixtures

**conftest.py** (if needed):

```python
import pytest

@pytest.fixture
def sample_state():
    """Provide a standard ResearchState for testing."""
    return {
        "message": "Test message",
        "context": {
            "query": "test query",
            "max_sources": 3,
            "title": "Test Report",
            "output_format": "markdown"
        }
    }
```

## Testing Patterns

### Given-When-Then Structure

All tests follow the **Given-When-Then** pattern for clarity:

```python
def test_research_node_success(mocker):
    # Given: Mock dependencies and prepare state
    mock_search = mocker.patch("cognitiva.services.langgraph.tools.web_search")
    mock_search.return_value = [
        {"url": "https://example.com", "title": "Test", "snippet": "Test snippet"}
    ]

    mock_fetch = mocker.patch("cognitiva.services.langgraph.tools.web_fetch")
    mock_fetch.return_value = "Test content"

    state = {
        "query": "test query",
        "context": {"max_sources": 1}
    }

    # When: Call the node function
    result = research_node(state)

    # Then: Verify the result
    assert "sources" in result
    assert len(result["sources"]) == 1
    assert result["sources"][0]["url"] == "https://example.com"
    assert result["sources"][0]["content"] == "Test content"
```

**Benefits:**

- Clear test structure
- Easy to understand intent
- Separates setup, execution, and verification
- Self-documenting

### Dependency Injection

Instead of patching internal implementations, we use **dependency injection**:

❌ **Old Approach (Patching):**

```python
def test_handle_message(mocker):
    # Patch internal graph creation
    mock_graph = mocker.patch("cognitiva.services.langgraph.graph._GRAPH")
    mock_graph.ainvoke.return_value = {"response": "Test"}

    result = await handle_message("test", {})
    assert result == "Test"
```

✅ **New Approach (Injection):**

```python
def test_handle_message(mocker):
    # Given: Create and inject mock graph
    mock_graph = MagicMock()
    mock_graph.ainvoke.return_value = {"response": "Test"}

    # When: Inject graph as parameter
    result = await handle_message("test", {}, graph=mock_graph)

    # Then: Verify behavior
    assert result == "Test"
    mock_graph.ainvoke.assert_called_once()
```

**Benefits:**

- No patching needed
- Clear dependencies
- Easier to maintain
- Better testability

### Type-Safe State Access

Use `.get()` for TypedDict fields to avoid type errors:

❌ **Direct Access:**

```python
sources = state["sources"]  # Error if sources not in state
```

✅ **Safe Access:**

```python
sources = state.get("sources", [])  # Returns [] if not present
```

## Test Categories

### 1. Unit Tests - Tools (`test_tools.py`)

**21 tests covering:**

#### HTML Stripping (5 tests)

```python
class TestStripHtml:
    def test_removes_tags(self):
        # Given: HTML with various tags
        html = "<p>Hello <b>world</b>!</p>"

        # When: Strip HTML
        result = strip_html(html)

        # Then: Only text remains
        assert result == "Hello world!"

    def test_removes_script_tags(self):
        # Given: HTML with script
        html = "<script>alert('XSS')</script><p>Safe content</p>"

        # When: Strip HTML
        result = strip_html(html)

        # Then: Script removed
        assert "alert" not in result
        assert "Safe content" in result
```

#### Web Search (4 tests)

```python
class TestWebSearch:
    def test_web_search_success(self, mocker):
        # Given: Mock httpx client
        mock_get = mocker.MagicMock()
        mock_get.json.return_value = {
            "results": [
                {"url": "https://example.com", "title": "Test", "body": "Snippet"}
            ]
        }

        mock_client = mocker.MagicMock()
        mock_client.get.return_value = mock_get
        mocker.patch("httpx.Client", return_value=mock_client)

        # When: Search the web
        results = web_search("test query", max_results=1)

        # Then: Results returned correctly
        assert len(results) == 1
        assert results[0]["url"] == "https://example.com"
```

#### Web Fetch (3 tests)

- Successful content fetch
- HTTP error handling
- Timeout handling

#### LLM Creation (6 tests)

- OpenAI provider
- Groq provider
- Ollama provider
- Invalid provider
- Missing API keys

#### LLM Calls (3 tests)

- Successful LLM invocation
- Custom model injection
- Error handling

### 2. Unit Tests - Nodes (`test_nodes.py`)

**19 tests covering:**

#### Normalize Context (3 tests)

```python
class TestNormalizeContext:
    def test_normalize_with_empty_context(self):
        # Given: Message with no context
        message = "What is GraphQL?"
        context_dict = {}

        # When: Normalize context
        result = normalize_context(message, context_dict)

        # Then: Query expanded with context
        assert "graphql" in result.lower()
        assert len(result) > len(message)
```

#### Prepare State (3 tests)

- Sets default context values
- Preserves provided context
- Normalizes query

#### Research Node (4 tests)

```python
class TestResearchNode:
    def test_research_success(self, mocker):
        # Given: Mock web search and fetch
        mock_search = mocker.patch("cognitiva.services.langgraph.tools.web_search")
        mock_search.return_value = [
            {"url": "http://example.com", "title": "Test", "snippet": "Snippet"}
        ]

        mock_fetch = mocker.patch("cognitiva.services.langgraph.tools.web_fetch")
        mock_fetch.return_value = "Full content"

        state = {"query": "test", "context": {"max_sources": 1}}

        # When: Run research node
        result = research_node(state)

        # Then: Sources added to state
        assert len(result.get("sources", [])) == 1
        assert result["sources"][0]["content"] == "Full content"
```

#### Draft Node (3 tests)

- Successful draft generation
- Uses sources from state
- Handles missing sources

#### Publish Node (3 tests)

- Publishes when enabled
- Skips when disabled
- Handles publish errors

#### Final Node (3 tests)

- Formats successful response
- Includes file path when published
- Returns error message on failure

### 3. Unit Tests - Graph (`test_graph.py`)

**11 tests covering:**

#### Build Graph (3 tests)

```python
class TestBuildGraph:
    def test_build_graph_with_injected_model(self, mocker):
        # Given: Mock chat model
        mock_model = MagicMock(spec=BaseChatModel)

        # When: Build graph with injected model
        graph = build_graph(chat_model=mock_model)

        # Then: Graph created successfully
        assert graph is not None
        assert hasattr(graph, "ainvoke")

    def test_build_graph_without_model(self):
        # Given: No injected model

        # When: Build graph (uses default model creation)
        graph = build_graph()

        # Then: Graph created successfully
        assert graph is not None
```

#### Handle Message (8 tests)

```python
class TestHandleMessage:
    async def test_handle_message_with_injected_graph(self, mocker):
        # Given: Mock graph
        mock_graph = MagicMock()
        mock_graph.ainvoke.return_value = {"response": "Test response"}

        # When: Handle message with injected graph
        result = await handle_message(
            message="test",
            context={},
            graph=mock_graph
        )

        # Then: Response returned correctly
        assert result == "Test response"
        mock_graph.ainvoke.assert_called_once()
```

### 4. Integration Tests - API (`test_message.py`, `test_publish.py`)

**5 tests covering:**

#### Message Endpoint (3 tests)

```python
from fastapi.testclient import TestClient
from cognitiva.app.main import app

client = TestClient(app)

def test_message_endpoint_success(mocker):
    # Given: Mock handle_message
    mock_handle = mocker.patch("cognitiva.app.main.handle_message")
    mock_handle.return_value = "Test response"

    # When: POST to /message
    response = client.post(
        "/message",
        json={"message": "test query", "context": {}}
    )

    # Then: Success response
    assert response.status_code == 200
    assert response.json() == {"response": "Test response"}
```

#### Publish Endpoint (2 tests)

- Successful publish (markdown)
- Successful publish (PDF)
- Email integration

## Mocking Strategies

### External APIs

```python
# Mock web requests
def test_web_fetch(mocker):
    mock_response = MagicMock()
    mock_response.text = "<html><body>Test</body></html>"

    mock_client = mocker.MagicMock()
    mock_client.__enter__().get.return_value = mock_response

    mocker.patch("httpx.Client", return_value=mock_client)

    result = web_fetch("http://example.com")
    assert "Test" in result
```

### LLM Providers

```python
# Mock LLM calls
def test_llm_draft(mocker):
    mock_llm = MagicMock(spec=BaseChatModel)
    mock_response = MagicMock()
    mock_response.content = "Generated draft"
    mock_llm.invoke.return_value = mock_response

    result = call_llm("test prompt", chat_model=mock_llm)
    assert result == "Generated draft"
```

### File System

```python
# Mock file operations
def test_publish(mocker, tmp_path):
    mocker.patch("cognitiva.services.publish_service.OUTPUT_DIR", str(tmp_path))

    path = publish_content("Test", "# Content", "markdown")

    assert Path(path).exists()
    assert Path(path).read_text() == "# Content"
```

### Email Service

```python
# Mock SMTP
def test_email_send(mocker):
    mock_smtp = MagicMock()
    mocker.patch("smtplib.SMTP", return_value=mock_smtp)

    send_email("test@example.com", "Subject", "Body")

    mock_smtp.__enter__().send_message.assert_called_once()
```

## Coverage Analysis

### Current Coverage

```bash
# Generate coverage report
uv run pytest --cov=cognitiva --cov-report=html

# View in browser
open htmlcov/index.html
```

**Expected Coverage:**

- **Overall:** ~90%
- **LangGraph services:** 100%
- **API routes:** 100%
- **Utility functions:** 100%

### Coverage Goals

| Module                        | Coverage | Tests             |
| ----------------------------- | -------- | ----------------- |
| `langgraph/tools.py`          | 100%     | 21                |
| `langgraph/nodes.py`          | 100%     | 19                |
| `langgraph/graph.py`          | 100%     | 11                |
| `app/main.py`                 | 100%     | 5                 |
| `services/email_service.py`   | 80%      | Manual testing    |
| `services/publish_service.py` | 90%      | Included in nodes |

## Best Practices

### ✅ Do

- **Use Given-When-Then** structure
- **Inject dependencies** instead of patching
- **Test one thing** per test
- **Use descriptive names:** `test_research_node_handles_missing_query`
- **Arrange-Act-Assert** pattern
- **Mock external dependencies** (APIs, file system, email)
- **Test error paths** (not just happy path)
- **Keep tests independent** (no shared state)

### ❌ Don't

- Don't test implementation details
- Don't use hardcoded sleep/wait times
- Don't skip test isolation
- Don't ignore test failures
- Don't mock what you don't own (too deeply)
- Don't write tests without assertions
- Don't commit commented-out tests

## Common Testing Scenarios

### Testing Async Functions

```python
import pytest

@pytest.mark.asyncio
async def test_async_handle_message():
    # Given: Mock graph
    mock_graph = MagicMock()
    mock_graph.ainvoke.return_value = {"response": "Test"}

    # When: Call async function
    result = await handle_message("test", {}, graph=mock_graph)

    # Then: Verify result
    assert result == "Test"
```

### Testing Exception Handling

```python
def test_error_handling(mocker):
    # Given: Mock that raises exception
    mock_search = mocker.patch("cognitiva.services.langgraph.tools.web_search")
    mock_search.side_effect = Exception("Network error")

    state = {"query": "test", "context": {"max_sources": 1}}

    # When: Call node
    result = research_node(state)

    # Then: Error captured in state
    assert "error" in result
    assert "Network error" in result["error"]
```

### Testing File Operations

```python
def test_file_creation(tmp_path):
    # Given: Temporary directory
    output_path = tmp_path / "test.md"

    # When: Write file
    output_path.write_text("# Test Content")

    # Then: File exists with correct content
    assert output_path.exists()
    assert "# Test" in output_path.read_text()
```

### Testing Configuration

```python
def test_with_env_vars(mocker):
    # Given: Mock environment variable
    mocker.patch.dict(os.environ, {"LLM_PROVIDER": "groq"})

    # When: Create chat model
    model = create_chat_model()

    # Then: Correct provider used
    assert isinstance(model, ChatGroq)
```

## Debugging Tests

### Print Debugging

```python
def test_with_debug(mocker):
    # Add print statements
    result = research_node(state)
    print(f"Result: {result}")

    # Use pytest -s to see output
    assert "sources" in result
```

### Pytest Debugging

```bash
# Drop into debugger on failure
uv run pytest --pdb

# Drop into debugger explicitly
def test_something():
    import pdb; pdb.set_trace()
    # ... test code ...
```

### Verbose Output

```bash
# Show full diff on assertion failures
uv run pytest -vv

# Show local variables in tracebacks
uv run pytest -l
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh

      - name: Install dependencies
        working-directory: backend
        run: uv pip install -e .

      - name: Run tests
        working-directory: backend
        run: uv run pytest --cov=cognitiva --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml
```

## Performance Testing

### Measure Test Duration

```bash
# Show slowest 10 tests
uv run pytest --durations=10
```

### Profile Tests

```python
import pytest
import time

@pytest.mark.slow
def test_heavy_operation():
    start = time.time()

    # ... test code ...

    duration = time.time() - start
    assert duration < 5.0, f"Test too slow: {duration}s"
```

## Next Steps

- [API Reference](api.md) - Test API endpoints
- [LangGraph Service](services/langgraph.md) - Understand workflow logic
- [Setup Guide](setup.md) - Configure test environment
- [Architecture](architecture.md) - Understand system design

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-mock](https://pytest-mock.readthedocs.io/)
- [Testing best practices](https://docs.python-guide.org/writing/tests/)
- [Given-When-Then pattern](https://martinfowler.com/bliki/GivenWhenThen.html)
