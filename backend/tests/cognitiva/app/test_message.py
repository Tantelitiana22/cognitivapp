from pytest_mock import MockerFixture
from fastapi.testclient import TestClient

from cognitiva.app.main import app, get_message_handler


client = TestClient(app)


def test_message_success(mocker: MockerFixture):
    # Create a mock handler
    mock_handler = mocker.Mock(return_value="hi there")

    # Override the dependency
    app.dependency_overrides[get_message_handler] = lambda: mock_handler

    response = client.post("/message", json={"message": "hello"})

    assert response.status_code == 200
    assert response.json() == {"response": "hi there"}
    mock_handler.assert_called_once_with("hello", None)

    # Clean up
    app.dependency_overrides.clear()


def test_message_with_context(mocker: MockerFixture):
    mock_handler = mocker.Mock(return_value="ok")
    app.dependency_overrides[get_message_handler] = lambda: mock_handler

    payload = {"message": "hello", "context": {"tone": "formal"}}
    response = client.post("/message", json=payload)

    assert response.status_code == 200
    mock_handler.assert_called_once_with("hello", {"tone": "formal"})

    app.dependency_overrides.clear()
