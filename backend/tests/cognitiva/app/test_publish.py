from pytest_mock import MockerFixture
from fastapi.testclient import TestClient
from cognitiva.app.main import app, get_publish_service, get_email_service


client = TestClient(app)


def test_publish_markdown_without_email(mocker: MockerFixture):
    publish_mock = mocker.Mock(
        return_value={"path": "/tmp/out.md", "format": "markdown"}
    )
    email_mock = mocker.Mock()

    app.dependency_overrides[get_publish_service] = lambda: publish_mock
    app.dependency_overrides[get_email_service] = lambda: email_mock

    payload = {
        "title": "Hello",
        "content": "# Title",
        "format": "markdown",
    }
    response = client.post("/publish", json=payload)

    assert response.status_code == 200
    assert response.json() == {"path": "/tmp/out.md", "format": "markdown"}
    publish_mock.assert_called_once_with(
        title="Hello",
        content="# Title",
        format="markdown",
    )
    email_mock.assert_not_called()

    app.dependency_overrides.clear()


def test_publish_with_email(mocker: MockerFixture):
    publish_mock = mocker.Mock(return_value={"path": "/tmp/out.pdf", "format": "pdf"})
    email_mock = mocker.Mock()

    app.dependency_overrides[get_publish_service] = lambda: publish_mock
    app.dependency_overrides[get_email_service] = lambda: email_mock

    payload = {
        "title": "Hello",
        "content": "# Title",
        "format": "pdf",
        "email": "user@example.com",
        "email_subject": "Subject",
        "email_body": "Body",
    }
    response = client.post("/publish", json=payload)

    assert response.status_code == 200
    email_mock.assert_called_once_with(
        to_address="user@example.com",
        subject="Subject",
        body="Body",
        attachments=["/tmp/out.pdf"],
    )

    app.dependency_overrides.clear()


def test_publish_validation_error(mocker):
    publish_mock = mocker.Mock(side_effect=ValueError("Invalid content format"))

    app.dependency_overrides[get_publish_service] = lambda: publish_mock

    payload = {
        "title": "Hello",
        "content": "# Title",
        "format": "markdown",  # Valid format, but service will raise error
    }
    response = client.post("/publish", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid content format"

    app.dependency_overrides.clear()
