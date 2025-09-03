"""Tests for utility functions."""

import os
from unittest.mock import patch

from src.utils.environment import is_env_truthy, is_read_only_mode, get_enabled_tools
from src.utils.logging import mask_sensitive
from src.utils.tools import should_include_tool, format_jira_issue


def test_is_env_truthy():
    """Test environment variable truth checking."""
    with patch.dict(os.environ, {"TEST_VAR": "true"}):
        assert is_env_truthy("TEST_VAR")
    
    with patch.dict(os.environ, {"TEST_VAR": "false"}):
        assert not is_env_truthy("TEST_VAR")
    
    with patch.dict(os.environ, {"TEST_VAR": "1"}):
        assert is_env_truthy("TEST_VAR")
    
    with patch.dict(os.environ, {}, clear=True):
        assert not is_env_truthy("MISSING_VAR")
        assert is_env_truthy("MISSING_VAR", "true")


def test_is_read_only_mode():
    """Test read-only mode detection."""
    with patch.dict(os.environ, {"READ_ONLY_MODE": "true"}):
        assert is_read_only_mode()
    
    with patch.dict(os.environ, {}, clear=True):
        assert not is_read_only_mode()


def test_get_enabled_tools():
    """Test enabled tools parsing."""
    with patch.dict(os.environ, {"ENABLED_TOOLS": "tool1,tool2,tool3"}):
        tools = get_enabled_tools()
        assert tools == ["tool1", "tool2", "tool3"]
    
    with patch.dict(os.environ, {"ENABLED_TOOLS": "tool1, tool2 , tool3 "}):
        tools = get_enabled_tools()
        assert tools == ["tool1", "tool2", "tool3"]
    
    with patch.dict(os.environ, {}, clear=True):
        tools = get_enabled_tools()
        assert tools is None


def test_mask_sensitive():
    """Test sensitive data masking."""
    assert mask_sensitive("secret123") == "...t123"
    assert mask_sensitive("abc") == "***"
    assert mask_sensitive("") == "None"
    assert mask_sensitive(None) == "None"
    assert mask_sensitive("verylongsecret", 6) == "...secret"


def test_should_include_tool():
    """Test tool inclusion logic."""
    # No filter means include all
    assert should_include_tool("any_tool", None)
    assert should_include_tool("any_tool", [])
    
    # With filter, only include specified tools
    enabled_tools = ["tool1", "tool2"]
    assert should_include_tool("tool1", enabled_tools)
    assert should_include_tool("tool2", enabled_tools)
    assert not should_include_tool("tool3", enabled_tools)


def test_format_jira_issue():
    """Test Jira issue formatting."""
    issue_data = {
        "key": "TEST-123",
        "id": "12345",
        "self": "https://test.atlassian.net/rest/api/2/issue/12345",
        "fields": {
            "summary": "Test issue",
            "description": "Test description",
            "project": {"key": "TEST", "name": "Test Project"},
            "issuetype": {"name": "Bug", "iconUrl": "icon.png"},
            "status": {
                "name": "Open",
                "statusCategory": {"name": "To Do"}
            },
            "assignee": {
                "name": "testuser",
                "displayName": "Test User",
                "emailAddress": "test@example.com"
            },
            "created": "2023-01-01T00:00:00.000Z",
            "labels": ["bug", "urgent"]
        }
    }
    
    formatted = format_jira_issue(issue_data)
    
    assert formatted["key"] == "TEST-123"
    assert formatted["summary"] == "Test issue"
    assert formatted["project"]["key"] == "TEST"
    assert formatted["assignee"]["display_name"] == "Test User"
    assert formatted["labels"] == ["bug", "urgent"]
    assert "https://test.atlassian.net/browse/TEST-123" in formatted["url"]
