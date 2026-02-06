# Contributing to Cognitiva

Thank you for your interest in contributing to Cognitiva! This guide will help you get started.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Code Standards](#code-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)

## Code of Conduct

### Our Standards

- **Be respectful** and inclusive
- **Be collaborative** and supportive
- **Be constructive** with feedback
- **Be patient** with newcomers

### Reporting Issues

If you experience unacceptable behavior, contact the project maintainers.

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git
- uv package manager

### Fork and Clone

1. **Fork the repository** on GitHub
2. **Clone your fork:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/cognitivapp.git
   cd cognitivapp
   ```
3. **Add upstream remote:**
   ```bash
   git remote add upstream https://github.com/Tantelitiana22/cognitivapp.git
   ```

### Setup Development Environment

**Backend:**

```bash
cd backend
uv pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your credentials
```

**Frontend:**

```bash
cd frontend
npm install
```

### Verify Setup

**Backend:**

```bash
cd backend
uv run pytest
```

**Frontend:**

```bash
cd frontend
npm run dev
```

## Development Workflow

### Branching Strategy

We use **Git Flow**:

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - New features
- `bugfix/*` - Bug fixes
- `hotfix/*` - Critical production fixes

### Creating a Feature Branch

```bash
# Update develop
git checkout develop
git pull upstream develop

# Create feature branch
git checkout -b feature/your-feature-name
```

### Making Changes

1. **Make your changes** in small, focused commits
2. **Follow code standards** (see below)
3. **Add tests** for new functionality
4. **Update documentation** if needed
5. **Commit with clear messages:**
   ```bash
   git commit -m "feat: add web search timeout configuration"
   ```

### Commit Message Format

We follow **Conventional Commits**:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**

- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style changes (formatting)
- `refactor` - Code refactoring
- `test` - Adding/updating tests
- `chore` - Maintenance tasks

**Examples:**

```
feat(langgraph): add support for Ollama provider

- Implement ChatOllama integration
- Add configuration for base URL
- Update create_chat_model factory

Closes #42
```

```
fix(publish): handle special characters in filenames

Previously, titles with special characters would cause
file creation to fail. This commit sanitizes filenames
before saving.

Fixes #128
```

### Syncing with Upstream

```bash
# Fetch upstream changes
git fetch upstream

# Rebase your branch
git rebase upstream/develop
```

## Code Standards

### Python (Backend)

#### Style Guide

Follow **PEP 8** and use **type hints**:

```python
from typing import Optional, List, Dict

def process_sources(
    sources: List[Dict[str, str]],
    max_count: Optional[int] = None
) -> List[Dict[str, str]]:
    """
    Process and filter sources.

    Args:
        sources: List of source dictionaries
        max_count: Maximum number of sources to return

    Returns:
        Filtered list of sources
    """
    if max_count is not None:
        sources = sources[:max_count]

    return sources
```

#### Code Formatting

Use **Black** and **isort**:

```bash
# Format code
black src/ tests/
isort src/ tests/

# Check formatting
black --check src/ tests/
isort --check-only src/ tests/
```

#### Linting

Use **flake8** and **mypy**:

```bash
# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

#### Configuration

**pyproject.toml:**

```toml
[tool.black]
line-length = 100
target-version = ['py311']

[tool.isort]
profile = "black"
line_length = 100

[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

### TypeScript (Frontend)

#### Style Guide

Follow **Airbnb Style Guide** with TypeScript:

```typescript
interface MessageRequest {
  message: string;
  context?: {
    maxSources?: number;
    outputFormat?: "markdown" | "pdf";
  };
}

async function sendMessage(request: MessageRequest): Promise<string> {
  const response = await fetch("/api/message", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  const data = await response.json();
  return data.response;
}
```

#### Formatting

Use **Prettier**:

```bash
# Format code
npm run format

# Check formatting
npm run format:check
```

#### Linting

Use **ESLint**:

```bash
# Lint code
npm run lint

# Fix automatically
npm run lint:fix
```

## Testing Guidelines

### Backend Testing

#### Write Tests for Everything

Every new feature must include tests:

```python
# tests/cognitiva/services/langgraph/test_new_feature.py

import pytest
from cognitiva.services.langgraph.new_feature import process_data


class TestProcessData:
    def test_process_data_success(self):
        # Given: Valid input data
        data = {"key": "value"}

        # When: Process the data
        result = process_data(data)

        # Then: Result is as expected
        assert result["processed"] is True
        assert result["key"] == "value"

    def test_process_data_with_invalid_input(self):
        # Given: Invalid input
        data = None

        # When/Then: Raises ValueError
        with pytest.raises(ValueError, match="Data cannot be None"):
            process_data(data)
```

#### Test Coverage Requirements

- **Minimum 80%** overall coverage
- **100%** for critical paths (LangGraph workflow)
- **All error paths** tested

```bash
# Check coverage
uv run pytest --cov=cognitiva --cov-report=term-missing

# Coverage must be >= 80%
uv run pytest --cov=cognitiva --cov-fail-under=80
```

#### Testing Best Practices

✅ **Do:**

- Use Given-When-Then structure
- Test one thing per test
- Use descriptive test names
- Mock external dependencies
- Test error cases

❌ **Don't:**

- Test implementation details
- Write tests without assertions
- Use sleep/wait in tests
- Share state between tests
- Skip failing tests

### Frontend Testing

Use **Jest** and **React Testing Library**:

```typescript
// components/__tests__/MessageForm.test.tsx

import { render, screen, fireEvent } from '@testing-library/react';
import MessageForm from '../MessageForm';

describe('MessageForm', () => {
  it('submits message on form submit', async () => {
    const onSubmit = jest.fn();
    render(<MessageForm onSubmit={onSubmit} />);

    const input = screen.getByPlaceholderText('Enter your message');
    fireEvent.change(input, { target: { value: 'Test message' } });

    const button = screen.getByText('Send');
    fireEvent.click(button);

    expect(onSubmit).toHaveBeenCalledWith('Test message');
  });
});
```

## Pull Request Process

### Before Submitting

1. ✅ **Tests pass locally:**

   ```bash
   cd backend && uv run pytest
   cd frontend && npm test
   ```

2. ✅ **Code is formatted:**

   ```bash
   cd backend && black src/ tests/ && isort src/ tests/
   cd frontend && npm run format
   ```

3. ✅ **Linting passes:**

   ```bash
   cd backend && flake8 src/ tests/ && mypy src/
   cd frontend && npm run lint
   ```

4. ✅ **Documentation updated** (if needed)

5. ✅ **Commit messages follow convention**

### Submitting PR

1. **Push your branch:**

   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create PR on GitHub:**
   - Base: `develop`
   - Head: `your-fork:feature/your-feature-name`
3. **Fill out PR template:**

   ```markdown
   ## Description

   Brief description of changes

   ## Type of Change

   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update

   ## Testing

   - [ ] Tests added/updated
   - [ ] All tests passing
   - [ ] Manual testing completed

   ## Checklist

   - [ ] Code follows style guidelines
   - [ ] Self-reviewed code
   - [ ] Commented complex code
   - [ ] Updated documentation
   - [ ] No new warnings

   ## Related Issues

   Closes #issue_number
   ```

4. **Request review** from maintainers

### Review Process

- Maintainers will review within **3 business days**
- Address review feedback promptly
- Keep PRs **small and focused**
- Be responsive to comments

### After Approval

- Squash commits if needed
- Maintainer will merge to `develop`
- Delete your feature branch

## Issue Reporting

### Bug Reports

Use the bug report template:

```markdown
**Describe the bug**
A clear description of the bug.

**To Reproduce**
Steps to reproduce:

1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**

- OS: [e.g. Ubuntu 22.04]
- Python version: [e.g. 3.11.6]
- Backend version: [e.g. 1.0.0]

**Additional context**
Any other relevant information.
```

### Feature Requests

Use the feature request template:

```markdown
**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
What you want to happen.

**Describe alternatives you've considered**
Alternative solutions or features.

**Additional context**
Any other relevant information.
```

### Issue Labels

- `bug` - Something isn't working
- `enhancement` - New feature or request
- `documentation` - Documentation improvements
- `good first issue` - Good for newcomers
- `help wanted` - Extra attention needed
- `wontfix` - Will not be worked on

## Project Structure

### Backend Structure

```
backend/
├── src/
│   └── cognitiva/
│       ├── app/           # FastAPI routes
│       ├── services/      # Business logic
│       │   └── langgraph/ # LangGraph workflow
│       ├── schemas/       # Pydantic models
│       └── utils/         # Utility functions
├── tests/                 # Test suite
├── pyproject.toml         # Dependencies
└── pytest.ini             # Test configuration
```

### Frontend Structure

```
frontend/
├── app/                   # Next.js app directory
│   ├── components/        # React components
│   ├── api/              # API routes
│   └── page.tsx          # Main page
├── public/               # Static assets
├── package.json          # Dependencies
└── tsconfig.json         # TypeScript config
```

## Documentation

### Updating Documentation

When adding features, update relevant docs:

- **API changes** → `docs/backend/api.md`
- **New services** → `docs/backend/services/`
- **Architecture changes** → `docs/backend/architecture.md`
- **Setup changes** → `docs/backend/setup.md`

### Documentation Format

Use **Markdown** with **Material for MkDocs** features:

````markdown
# Page Title

Brief introduction.

## Section

Content with code examples:

```python
# Code example
def example():
    pass
```

!!! note
Important information in admonition.

=== "Tab 1"
Content for tab 1

=== "Tab 2"
Content for tab 2
````

### Building Docs Locally

```bash
# Install MkDocs
pip install mkdocs-material

# Serve locally
mkdocs serve

# Build static site
mkdocs build
```

## Community

### Getting Help

- **GitHub Discussions** - Questions and general discussion
- **GitHub Issues** - Bug reports and feature requests
- **Pull Requests** - Code contributions

### Staying Updated

- Watch the repository for updates
- Follow the changelog
- Subscribe to release notifications

## Recognition

Contributors are recognized in:

- `CONTRIBUTORS.md` file
- Release notes
- GitHub contributor graph

Thank you for contributing to Cognitiva! 🎉

## Additional Resources

- [Development Setup](backend/setup.md)
- [Testing Guide](backend/testing.md)
- [Architecture Overview](backend/architecture.md)
- [API Reference](backend/api.md)
