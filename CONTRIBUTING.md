# Contributing to Jira MCP Server

Thank you for your interest in contributing to the Jira MCP Server! This document provides guidelines for contributing to the project.

## Development Setup

### Prerequisites
- Python 3.11 or higher
- Docker (optional, for containerized development)
- Git

### Local Development

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ankitwas/cutomgpt_mcp_server.git
   cd cutomgpt_mcp_server
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"  # Install development dependencies
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your Jira credentials
   ```

5. **Run tests**:
   ```bash
   pytest
   ```

6. **Run the server**:
   ```bash
   python -m src.main --verbose
   ```

### Docker Development

1. **Build the container**:
   ```bash
   docker build -t jira-mcp-server .
   ```

2. **Run with Docker Compose**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   docker-compose up
   ```

## Code Quality

### Linting and Formatting

We use several tools to maintain code quality:

```bash
# Format code with black
black src/ tests/

# Lint with ruff
ruff check src/ tests/

# Type checking with mypy
mypy src/
```

### Pre-commit Hooks

Install pre-commit hooks to automatically run checks:

```bash
pip install pre-commit
pre-commit install
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_config.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Place test files in the `tests/` directory
- Follow the naming convention `test_*.py`
- Use descriptive test function names
- Include both unit and integration tests
- Mock external dependencies appropriately

Example test:

```python
import pytest
from unittest.mock import patch

def test_jira_config_validation():
    """Test that Jira configuration validates correctly."""
    # Test implementation here
    pass
```

## Adding New Features

### Jira Tools

To add a new Jira tool:

1. **Create input model** in `src/jira/tools.py`:
   ```python
   class NewToolInput(BaseModel):
       param1: str = Field(description="Description")
       param2: Optional[int] = Field(default=None, description="Optional param")
   ```

2. **Add client method** in `src/jira/client.py`:
   ```python
   async def new_operation(self, param1: str, param2: Optional[int] = None) -> Dict[str, Any]:
       return await self._request("GET", f"/endpoint/{param1}", params={"param2": param2})
   ```

3. **Register tool** in `src/jira/tools.py`:
   ```python
   @server.tool(name="jira_new_tool", description="Description of new tool")
   @require_jira_client
   async def jira_new_tool(client: JiraClient, input_data: NewToolInput) -> Dict[str, Any]:
       return await client.new_operation(input_data.param1, input_data.param2)
   ```

4. **Add tests** in `tests/test_tools.py`

### Configuration Options

To add new configuration options:

1. **Update JiraConfig** in `src/jira/config.py`
2. **Add environment variable** handling
3. **Update `.env.example`**
4. **Add tests** for the new configuration
5. **Update documentation**

## Documentation

### README Updates

When adding features:
- Update the features list
- Add usage examples
- Update configuration documentation

### Code Documentation

- Use docstrings for all public functions and classes
- Follow Google docstring format
- Include type hints for all function parameters and return values
- Comment complex logic

Example:

```python
async def search_issues(
    self,
    jql: str,
    max_results: int = 50,
) -> Dict[str, Any]:
    """Search for Jira issues using JQL.
    
    Args:
        jql: JQL query string
        max_results: Maximum number of results to return
        
    Returns:
        Dictionary containing search results
        
    Raises:
        JiraError: If the API request fails
    """
```

## Submitting Changes

### Pull Request Process

1. **Fork the repository** and create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the coding standards

3. **Add tests** for new functionality

4. **Run the full test suite**:
   ```bash
   pytest
   ruff check src/ tests/
   mypy src/
   ```

5. **Commit your changes** with a descriptive message:
   ```bash
   git commit -m "Add support for Jira issue linking"
   ```

6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a pull request** with:
   - Clear description of changes
   - Link to any related issues
   - Screenshots if applicable
   - Test results

### Commit Message Format

Use clear, descriptive commit messages:

```
Add support for Jira issue transitions

- Implement transition_issue tool
- Add transition validation
- Update tests and documentation

Fixes #123
```

### Code Review

All pull requests require code review:
- Address all review comments
- Keep pull requests focused and small
- Ensure CI passes
- Update documentation as needed

## Release Process

For maintainers:

1. **Update version** in `pyproject.toml`
2. **Update CHANGELOG.md**
3. **Create release tag**:
   ```bash
   git tag -a v1.1.0 -m "Release v1.1.0"
   git push origin v1.1.0
   ```
4. **GitHub Actions** will automatically build and publish

## Getting Help

- **Issues**: Create an issue for bugs or feature requests
- **Discussions**: Use GitHub Discussions for questions
- **Documentation**: Check the README and code comments

## Code of Conduct

- Be respectful and inclusive
- Follow the project's coding standards
- Help others learn and contribute
- Focus on constructive feedback

Thank you for contributing to the Jira MCP Server!
