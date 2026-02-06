# API Reference

Complete reference for all Cognitiva backend API endpoints.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. Future versions may implement API key authentication.

## Endpoints

### GET /

Health check endpoint.

**Response:**

```json
{
  "message": "Cognitiva API"
}
```

**Example:**

```bash
curl http://localhost:8000/
```

---

### POST /message

Process a research request and generate a report.

**Request Body:**

| Field     | Type   | Required | Description                      |
| --------- | ------ | -------- | -------------------------------- |
| `message` | string | Yes      | The research question or topic   |
| `context` | object | No       | Additional configuration options |

**Context Options:**

| Field           | Type    | Default                    | Description                            |
| --------------- | ------- | -------------------------- | -------------------------------------- |
| `query`         | string  | `message`                  | Custom search query                    |
| `output_format` | string  | `"markdown"`               | Output format: `"markdown"` or `"pdf"` |
| `title`         | string  | `"Cognitiva IT Brief"`     | Document title                         |
| `max_sources`   | integer | `3`                        | Number of sources to fetch             |
| `audience`      | string  | `"technical stakeholders"` | Target audience                        |
| `tone`          | string  | `"clear and pragmatic"`    | Writing tone                           |
| `publish`       | boolean | `true`                     | Whether to save output file            |

**Example Request:**

=== "Basic"
`bash
    curl -X POST http://localhost:8000/message \
      -H "Content-Type: application/json" \
      -d '{
        "message": "What are the best practices for FastAPI development?"
      }'
    `

=== "With Context"
`bash
    curl -X POST http://localhost:8000/message \
      -H "Content-Type: application/json" \
      -d '{
        "message": "Explain GraphQL",
        "context": {
          "title": "GraphQL Guide",
          "max_sources": 5,
          "output_format": "pdf",
          "audience": "backend developers",
          "tone": "technical and detailed"
        }
      }'
    `

=== "Python"
```python
import requests

    response = requests.post(
        "http://localhost:8000/message",
        json={
            "message": "What is Kubernetes?",
            "context": {
                "max_sources": 3,
                "publish": False
            }
        }
    )
    print(response.json())
    ```

=== "JavaScript"
`javascript
    const response = await fetch('http://localhost:8000/message', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: 'Explain microservices',
        context: {
          max_sources: 4,
          tone: 'beginner-friendly'
        }
      })
    });
    const data = await response.json();
    console.log(data);
    `

**Response:**

```json
{
  "response": "# GraphQL Guide\n\n## Summary\n...\n\n---\nSaved pdf to /path/to/output.pdf"
}
```

**Status Codes:**

| Code | Description           |
| ---- | --------------------- |
| 200  | Success               |
| 400  | Invalid request body  |
| 500  | Internal server error |

---

### POST /publish

Publish content to a file and optionally send via email.

**Request Body:**

| Field           | Type   | Required | Description                                |
| --------------- | ------ | -------- | ------------------------------------------ |
| `title`         | string | Yes      | Document title                             |
| `content`       | string | Yes      | Markdown content to publish                |
| `format`        | string | Yes      | Output format: `"markdown"` or `"pdf"`     |
| `email`         | string | No       | Email address to send the document         |
| `email_subject` | string | No       | Email subject line (required if email set) |
| `email_body`    | string | No       | Email body text (required if email set)    |

**Example Request:**

=== "Markdown Only"
`bash
    curl -X POST http://localhost:8000/publish \
      -H "Content-Type: application/json" \
      -d '{
        "title": "My Report",
        "content": "# Report\n\nContent here...",
        "format": "markdown"
      }'
    `

=== "PDF with Email"
`bash
    curl -X POST http://localhost:8000/publish \
      -H "Content-Type: application/json" \
      -d '{
        "title": "Q4 Analysis",
        "content": "# Q4 Analysis\n\n...",
        "format": "pdf",
        "email": "user@example.com",
        "email_subject": "Q4 Analysis Report",
        "email_body": "Please find the Q4 analysis attached."
      }'
    `

=== "Python"
```python
import requests

    response = requests.post(
        "http://localhost:8000/publish",
        json={
            "title": "Technical Report",
            "content": "# Technical Report\\n\\nFindings...",
            "format": "pdf",
            "email": "team@company.com",
            "email_subject": "New Technical Report",
            "email_body": "Attached is our latest technical report."
        }
    )
    print(response.json())
    ```

=== "JavaScript"
`javascript
    const response = await fetch('http://localhost:8000/publish', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        title: 'Research Findings',
        content: '# Research Findings\\n\\n...',
        format: 'markdown',
        email: 'researcher@university.edu',
        email_subject: 'Research Findings',
        email_body: 'Please review the attached findings.'
      })
    });
    const data = await response.json();
    console.log(data);
    `

**Response:**

```json
{
  "path": "/absolute/path/to/output.pdf",
  "format": "pdf"
}
```

**Status Codes:**

| Code | Description                                   |
| ---- | --------------------------------------------- |
| 200  | Success                                       |
| 400  | Invalid request body                          |
| 422  | Validation error (email without subject/body) |
| 500  | Internal server error                         |

---

## Interactive Documentation

The backend provides interactive API documentation using:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

These interfaces allow you to:

- Explore all endpoints
- View request/response schemas
- Test API calls directly in the browser
- Download OpenAPI specification

## Error Handling

All endpoints return errors in a consistent format:

**Error Response:**

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common Error Scenarios:**

### Invalid Request Body

```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### LLM Provider Error

```json
{
  "detail": "Missing OPENAI_API_KEY for OpenAI provider."
}
```

### Email Configuration Error

```json
{
  "detail": "SMTP configuration incomplete. Check SMTP_HOST, SMTP_USERNAME, SMTP_PASSWORD."
}
```

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production deployments.

## CORS Configuration

The API allows cross-origin requests from:

- `http://localhost:3000` (Next.js frontend)

To add additional origins, modify the CORS middleware in `app/main.py`.

## Request Examples

### Complete Research Workflow

```python
import requests

# 1. Submit research request
response = requests.post(
    "http://localhost:8000/message",
    json={
        "message": "What are the latest trends in serverless computing?",
        "context": {
            "title": "Serverless Computing Trends 2026",
            "max_sources": 5,
            "output_format": "markdown",
            "audience": "cloud architects",
            "tone": "technical and forward-looking",
            "publish": True
        }
    }
)

# 2. Get the generated report
result = response.json()
report = result["response"]

# 3. Optionally, re-publish in different format
if "markdown" in report:
    # Extract just the markdown content (before separator)
    content = report.split("\\n---\\n")[0]

    requests.post(
        "http://localhost:8000/publish",
        json={
            "title": "Serverless Computing Trends 2026",
            "content": content,
            "format": "pdf",
            "email": "team@company.com",
            "email_subject": "Serverless Trends Report",
            "email_body": "Please review the attached report."
        }
    )
```

### Batch Processing

```python
import requests
from concurrent.futures import ThreadPoolExecutor

topics = [
    "Python async programming best practices",
    "Docker containerization strategies",
    "GraphQL vs REST API comparison"
]

def research_topic(topic):
    response = requests.post(
        "http://localhost:8000/message",
        json={
            "message": topic,
            "context": {"max_sources": 3, "publish": True}
        }
    )
    return response.json()

# Process topics concurrently
with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(research_topic, topics))

for topic, result in zip(topics, results):
    print(f"{topic}: {len(result['response'])} chars")
```

## Next Steps

- [LangGraph Service](services/langgraph.md) - Understand the research workflow
- [Setup Guide](setup.md) - Configure your environment
- [Testing Guide](testing.md) - Test the API endpoints
