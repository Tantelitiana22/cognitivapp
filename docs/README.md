# Documentation

This directory contains the complete documentation for the Cognitiva project, built with [MkDocs](https://www.mkdocs.org/) and the [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) theme.

## Quick Start

### View Documentation Locally

```bash
# From the project root
./backend/.venv/bin/mkdocs serve

# Or if mkdocs is in your PATH
mkdocs serve
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

### Build Documentation

```bash
# Build static site
./backend/.venv/bin/mkdocs build

# Output will be in site/ directory
```

## Documentation Structure

```
docs/
├── index.md                      # Landing page
├── contributing.md               # Contribution guidelines
├── backend/
│   ├── overview.md              # Backend overview
│   ├── setup.md                 # Setup instructions
│   ├── architecture.md          # System architecture
│   ├── api.md                   # API reference
│   ├── testing.md               # Testing guide
│   ├── deployment.md            # Deployment guide
│   └── services/
│       ├── langgraph.md         # LangGraph workflow
│       ├── email.md             # Email service
│       └── publish.md           # Publish service
└── frontend/
    └── overview.md              # Frontend overview
```

## Key Documentation Pages

### For Developers

- **[Setup Guide](backend/setup.md)** - Get started with development
- **[Architecture](backend/architecture.md)** - Understand system design
- **[Testing Guide](backend/testing.md)** - Write and run tests
- **[Contributing](contributing.md)** - Contribution guidelines

### For Users

- **[API Reference](backend/api.md)** - Complete API documentation
- **[LangGraph Service](backend/services/langgraph.md)** - Workflow details
- **[Deployment Guide](backend/deployment.md)** - Production deployment

## Features

### Built-in Features

- 🔍 **Search** - Full-text search across all documentation
- 🌓 **Dark/Light Mode** - Toggle theme preference
- 📱 **Responsive** - Mobile-friendly design
- 🔗 **Navigation** - Tabbed navigation and sidebar
- 📊 **Diagrams** - Mermaid diagrams for visualizations
- 💻 **Code Highlighting** - Syntax highlighting for multiple languages

### Interactive Elements

- **Tabbed Content** - Multiple platform examples
- **Admonitions** - Notes, warnings, and tips
- **Code Blocks** - With language-specific highlighting
- **Mermaid Diagrams** - Architecture and flow diagrams

## Editing Documentation

### Markdown Files

All documentation is written in Markdown with Material extensions:

````markdown
# Page Title

Introduction paragraph.

## Section

Content with code:

​`python
def example():
    return "Hello, World!"
​`

!!! note "Important"
This is an admonition block.

=== "Tab 1"
Content for tab 1

=== "Tab 2"
Content for tab 2
````

### Adding New Pages

1. Create a new `.md` file in the appropriate directory
2. Add it to navigation in `mkdocs.yml`:
   ```yaml
   nav:
     - Section:
         - "Page Title": "path/to/page.md"
   ```
3. Build and verify the page appears

### Mermaid Diagrams

````markdown
​`mermaid
graph LR
    A[Start] --> B[Process]
    B --> C[End]
​`
````

## Configuration

Documentation is configured in [`mkdocs.yml`](../mkdocs.yml):

- **Site metadata** (name, description, URL)
- **Theme configuration** (colors, features)
- **Navigation structure**
- **Plugins** (search, mkdocstrings)
- **Markdown extensions** (mermaid, code highlighting)

## Deployment

### GitHub Pages

```bash
# Deploy to GitHub Pages
mkdocs gh-deploy
```

### Custom Hosting

Build and serve the `site/` directory with any static hosting:

```bash
# Build documentation
mkdocs build

# Serve with Python
cd site && python -m http.server 8000

# Or with nginx, Apache, etc.
```

## Dependencies

Documentation requires these Python packages:

```bash
mkdocs-material         # Material theme
mkdocstrings[python]    # API documentation
pymdown-extensions      # Markdown extensions
```

Install with:

```bash
cd backend
uv pip install mkdocs-material "mkdocstrings[python]" pymdown-extensions
```

## Contributing to Docs

When contributing:

1. ✅ Update relevant documentation for code changes
2. ✅ Test locally with `mkdocs serve`
3. ✅ Check for broken links
4. ✅ Follow existing documentation style
5. ✅ Include code examples where helpful
6. ✅ Use diagrams for complex concepts

See [Contributing Guide](contributing.md) for more details.

## Resources

- [MkDocs Documentation](https://www.mkdocs.org/)
- [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
- [Mermaid Diagrams](https://mermaid.js.org/)
- [Python Markdown Extensions](https://facelessuser.github.io/pymdown-extensions/)
