# Publish Service

The publish service handles converting markdown content to different formats and saving to files.

## Overview

The publish service provides functionality to:

- Save markdown content to `.md` files
- Convert markdown to PDF using WeasyPrint
- Generate unique filenames with timestamps
- Integrate with email service for delivery

## Supported Formats

### Markdown

**Extension:** `.md`

**Features:**

- Direct file write
- No conversion needed
- Fast and lightweight
- Portable format

**Use Case:** Quick saves, version control, plaintext delivery

---

### PDF

**Extension:** `.pdf`

**Features:**

- Professional appearance
- Consistent formatting across platforms
- Print-ready output
- Embedded fonts and images

**Use Case:** Reports, documentation, email attachments

**Rendering Engine:** WeasyPrint with GTK3 support

---

## Configuration

### Output Directory

```python
OUTPUT_DIR = "src/outputs/"
```

All generated files are saved to this directory relative to the backend root.

### PDF Dependencies

PDF generation requires system-level dependencies:

=== "Ubuntu/Debian"
`bash
    sudo apt-get update
    sudo apt-get install -y \
        python3-dev \
        python3-pip \
        python3-cffi \
        libcairo2 \
        libpango-1.0-0 \
        libpangocairo-1.0-0 \
        libgdk-pixbuf2.0-0 \
        libffi-dev \
        shared-mime-info
    `

=== "macOS"
`bash
    brew install cairo pango gdk-pixbuf libffi
    `

=== "Windows"
Download GTK3 runtime from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer

### Python Dependencies

```toml
# pyproject.toml
[project]
dependencies = [
    "weasyprint>=60.0",
    # ... other dependencies
]
```

Install with:

```bash
uv pip install weasyprint
```

## Usage

### Function Signature

```python
def publish_content(
    title: str,
    content: str,
    format: str = "markdown"
) -> str:
    """
    Publish content to a file.

    Args:
        title: Document title (used for filename)
        content: Markdown content to publish
        format: Output format - "markdown" or "pdf"

    Returns:
        Absolute path to the created file

    Raises:
        ValueError: If format is not supported
        Exception: If file creation fails
    """
```

### Basic Examples

=== "Markdown"
```python
from cognitiva.services.publish_service import publish_content

    content = """
    # My Report

    ## Summary
    This is a test report.

    ## Details
    - Point 1
    - Point 2
    """

    path = publish_content(
        title="Test Report",
        content=content,
        format="markdown"
    )

    print(f"Saved to: {path}")
    # Output: /path/to/backend/src/outputs/test_report_20240115_143022.md
    ```

=== "PDF"
```python
from cognitiva.services.publish_service import publish_content

    content = """
    # Technical Documentation

    ## Overview
    This document covers important topics.

    ## Code Example
    ```python
    def hello():
        print("Hello, World!")
    ```

    ## Conclusion
    Key takeaways and next steps.
    """

    path = publish_content(
        title="Technical Docs",
        content=content,
        format="pdf"
    )

    print(f"PDF saved to: {path}")
    # Output: /path/to/backend/src/outputs/technical_docs_20240115_143022.pdf
    ```

### From API Endpoint

```bash
curl -X POST http://localhost:8000/publish \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q4 Report",
    "content": "# Q4 Report\n\n## Summary\nResults...",
    "format": "pdf"
  }'
```

**Response:**

```json
{
  "path": "/home/user/cognitiva/backend/src/outputs/q4_report_20240115_143022.pdf",
  "format": "pdf"
}
```

### From LangGraph Workflow

The `publish_node` automatically calls `publish_content`:

```python
# In nodes.py
def publish_node(state: ResearchState) -> ResearchState:
    context = state.get("context", {})

    if not context.get("publish", True):
        return state

    draft = state.get("draft", "")
    title = context.get("title", "Cognitiva IT Brief")
    output_format = context.get("output_format", "markdown")

    path = publish_content(title, draft, output_format)

    return {**state, "path": path}
```

## Implementation Details

### Filename Generation

```python
import re
from datetime import datetime

def sanitize_filename(title: str) -> str:
    """Convert title to safe filename."""
    # Convert to lowercase
    safe = title.lower()
    # Replace spaces and special chars with underscores
    safe = re.sub(r'[^\w\s-]', '', safe)
    safe = re.sub(r'[-\s]+', '_', safe)
    return safe.strip('_')

def generate_filename(title: str, format: str) -> str:
    """Generate unique filename with timestamp."""
    base = sanitize_filename(title)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = "md" if format == "markdown" else "pdf"
    return f"{base}_{timestamp}.{ext}"
```

**Example Transformations:**

| Title               | Filename                               |
| ------------------- | -------------------------------------- |
| "My Report"         | `my_report_20240115_143022.md`         |
| "GraphQL: A Guide!" | `graphql_a_guide_20240115_143022.pdf`  |
| "Q4-2024 Analysis"  | `q4_2024_analysis_20240115_143022.pdf` |

### Markdown Publishing

```python
def publish_markdown(title: str, content: str) -> str:
    """Save markdown to file."""
    filename = generate_filename(title, "markdown")
    filepath = os.path.join(OUTPUT_DIR, filename)

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Write content
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return os.path.abspath(filepath)
```

### PDF Publishing

```python
from weasyprint import HTML
from io import BytesIO

def publish_pdf(title: str, content: str) -> str:
    """Convert markdown to PDF and save."""
    # Convert markdown to HTML
    from markdown import markdown
    html_content = markdown(
        content,
        extensions=[
            'fenced_code',
            'tables',
            'codehilite'
        ]
    )

    # Wrap in HTML document
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>{title}</title>
        <style>
            body {{
                font-family: 'Helvetica', 'Arial', sans-serif;
                line-height: 1.6;
                max-width: 800px;
                margin: 40px auto;
                padding: 20px;
                color: #333;
            }}
            h1, h2, h3 {{ color: #2c3e50; }}
            code {{
                background: #f4f4f4;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
            }}
            pre {{
                background: #f4f4f4;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 20px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }}
            th {{ background-color: #f8f9fa; }}
        </style>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    # Generate filename and path
    filename = generate_filename(title, "pdf")
    filepath = os.path.join(OUTPUT_DIR, filename)

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Convert HTML to PDF
    HTML(string=full_html).write_pdf(filepath)

    return os.path.abspath(filepath)
```

### Main Function

```python
def publish_content(title: str, content: str, format: str = "markdown") -> str:
    """Publish content in the specified format."""
    if format == "markdown":
        return publish_markdown(title, content)
    elif format == "pdf":
        return publish_pdf(title, content)
    else:
        raise ValueError(f"Unsupported format: {format}")
```

## PDF Styling

### Custom CSS

Modify the inline CSS to customize PDF appearance:

```python
# Professional style
PROFESSIONAL_STYLE = """
body {
    font-family: 'Georgia', serif;
    font-size: 12pt;
    line-height: 1.8;
    color: #1a1a1a;
}
h1 {
    font-size: 24pt;
    border-bottom: 2px solid #2c3e50;
    padding-bottom: 10px;
}
h2 {
    font-size: 18pt;
    margin-top: 30px;
    color: #34495e;
}
"""

# Minimal style
MINIMAL_STYLE = """
body {
    font-family: 'Helvetica Neue', sans-serif;
    font-size: 11pt;
    color: #000;
}
h1, h2, h3 { font-weight: 300; }
```

### Page Settings

```python
PAGE_STYLE = """
@page {
    size: A4;
    margin: 2cm;

    @top-right {
        content: "Page " counter(page) " of " counter(pages);
        font-size: 9pt;
        color: #666;
    }
}
"""
```

### Syntax Highlighting

Use `codehilite` extension with Pygments:

```python
from markdown import markdown
from pygments.formatters import HtmlFormatter

# Generate CSS for code highlighting
formatter = HtmlFormatter(style='monokai')
code_css = formatter.get_style_defs('.codehilite')

html_content = markdown(
    content,
    extensions=['fenced_code', 'codehilite']
)
```

## Error Handling

### File System Errors

```python
try:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
except PermissionError:
    raise Exception(f"No write permission for {OUTPUT_DIR}")
except OSError as e:
    raise Exception(f"Failed to create output directory: {str(e)}")
```

### WeasyPrint Errors

```python
try:
    HTML(string=html_content).write_pdf(filepath)
except Exception as e:
    raise Exception(f"PDF generation failed: {str(e)}")
```

**Common Issues:**

| Error                          | Cause          | Solution                      |
| ------------------------------ | -------------- | ----------------------------- |
| `OSError: cannot load library` | Missing GTK3   | Install system dependencies   |
| `FontError`                    | Font not found | Install required fonts        |
| `MemoryError`                  | Large document | Reduce content size or images |

## Testing

### Unit Tests

```python
import pytest
from pathlib import Path

def test_publish_markdown(tmp_path, mocker):
    # Given: Mock output directory
    mocker.patch("cognitiva.services.publish_service.OUTPUT_DIR", str(tmp_path))

    # When: Publish markdown
    path = publish_content(
        title="Test Report",
        content="# Test\n\nContent here.",
        format="markdown"
    )

    # Then: File created with correct content
    assert Path(path).exists()
    assert Path(path).suffix == ".md"

    content = Path(path).read_text()
    assert "# Test" in content
    assert "Content here." in content

def test_publish_pdf(tmp_path, mocker):
    # Given: Mock output directory
    mocker.patch("cognitiva.services.publish_service.OUTPUT_DIR", str(tmp_path))

    # When: Publish PDF
    path = publish_content(
        title="Test PDF",
        content="# PDF Test\n\nSome content.",
        format="pdf"
    )

    # Then: PDF file created
    assert Path(path).exists()
    assert Path(path).suffix == ".pdf"
    assert Path(path).stat().st_size > 0

def test_sanitize_filename():
    # Test various title formats
    assert sanitize_filename("My Report") == "my_report"
    assert sanitize_filename("Test: Special!") == "test_special"
    assert sanitize_filename("Multi   Spaces") == "multi_spaces"
```

### Integration Tests

```python
def test_full_publishing_workflow():
    # Given: Research content
    content = """
    # GraphQL Research

    ## Summary
    GraphQL is a query language for APIs.

    ## Key Benefits
    - Type safety
    - Efficient data fetching
    - Strong tooling
    """

    # When: Publish as both formats
    md_path = publish_content("GraphQL Guide", content, "markdown")
    pdf_path = publish_content("GraphQL Guide", content, "pdf")

    # Then: Both files created successfully
    assert os.path.exists(md_path)
    assert os.path.exists(pdf_path)

    # Cleanup
    os.remove(md_path)
    os.remove(pdf_path)
```

## Performance Considerations

### File Size Limits

- Markdown: No practical limit
- PDF: WeasyPrint handles ~50MB documents efficiently
- For larger documents, consider splitting into chapters

### Generation Time

| Format   | Typical Time | Bottleneck     |
| -------- | ------------ | -------------- |
| Markdown | < 10ms       | File I/O       |
| PDF      | 100-500ms    | HTML rendering |

### Optimization Tips

```python
# Cache markdown parser
from markdown import Markdown
md_parser = Markdown(extensions=['fenced_code', 'tables'])

def publish_pdf_optimized(title, content):
    # Reuse parser instance
    html_content = md_parser.convert(content)
    md_parser.reset()  # Prepare for next use
    # ... rest of PDF generation
```

## Monitoring

### File Tracking

```python
import logging

logger = logging.getLogger(__name__)

def publish_content(title, content, format):
    start_time = time.time()

    try:
        path = _publish(title, content, format)
        duration = time.time() - start_time
        size = os.path.getsize(path)

        logger.info(f"Published {format}: {path} ({size} bytes, {duration:.2f}s)")
        return path

    except Exception as e:
        logger.error(f"Publish failed for '{title}' ({format}): {str(e)}")
        raise
```

### Metrics to Track

- Files generated per day
- Average generation time by format
- File sizes distribution
- Error rates by format

## Future Enhancements

### Additional Formats

- **HTML:** Standalone HTML files with embedded CSS
- **DOCX:** Microsoft Word format using `python-docx`
- **EPUB:** eBook format for longer documents

### Cloud Storage

```python
# Upload to S3
import boto3

def publish_to_s3(title, content, format):
    local_path = publish_content(title, content, format)

    s3 = boto3.client('s3')
    s3.upload_file(
        local_path,
        'cognitiva-reports',
        os.path.basename(local_path)
    )

    return f"s3://cognitiva-reports/{os.path.basename(local_path)}"
```

### Template Support

```python
from jinja2 import Template

def publish_with_template(title, content, template_name):
    template = load_template(template_name)
    html = template.render(title=title, content=content)
    return HTML(string=html).write_pdf(...)
```

## Next Steps

- [Email Service](email.md) - Send published files via email
- [LangGraph Service](langgraph.md) - Understand content generation
- [Testing Guide](../testing.md) - Test publish functionality
