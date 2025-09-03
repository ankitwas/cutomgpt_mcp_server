"""Tests for Jira configuration."""

import os
import pytest
from unittest.mock import patch

from src.jira.config import JiraConfig


def test_jira_config_from_env_basic():
    """Test basic Jira configuration from environment."""
    with patch.dict(os.environ, {
        "JIRA_URL": "https://test.atlassian.net",
        "JIRA_USERNAME": "test@example.com",
        "JIRA_API_TOKEN": "test_token"
    }):
        config = JiraConfig.from_env()
        assert config.url == "https://test.atlassian.net"
        assert config.username == "test@example.com"
        assert config.api_token == "test_token"
        assert config.is_configured()


def test_jira_config_from_env_personal_token():
    """Test Jira configuration with personal token."""
    with patch.dict(os.environ, {
        "JIRA_URL": "https://jira.company.com",
        "JIRA_PERSONAL_TOKEN": "personal_token_123"
    }, clear=True):
        config = JiraConfig.from_env()
        assert config.url == "https://jira.company.com"
        assert config.personal_token == "personal_token_123"
        assert config.is_configured()


def test_jira_config_missing_url():
    """Test configuration fails without URL."""
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="JIRA_URL environment variable is required"):
            JiraConfig.from_env()


def test_jira_config_not_configured():
    """Test configuration is not considered configured without auth."""
    with patch.dict(os.environ, {
        "JIRA_URL": "https://test.atlassian.net"
    }, clear=True):
        config = JiraConfig.from_env()
        assert not config.is_configured()


def test_jira_config_auth_headers():
    """Test authentication header generation."""
    # Test with username/token
    config = JiraConfig(
        url="https://test.com",
        username="user",
        api_token="token"
    )
    headers = config.get_auth_header()
    assert "Authorization" in headers
    assert headers["Authorization"].startswith("Basic")
    
    # Test with personal token
    config = JiraConfig(
        url="https://test.com",
        personal_token="pat_token"
    )
    headers = config.get_auth_header()
    assert headers["Authorization"] == "Bearer pat_token"


def test_jira_config_mask_sensitive():
    """Test sensitive data masking."""
    config = JiraConfig(
        url="https://test.com",
        username="user",
        api_token="secret_token",
        personal_token="secret_pat"
    )
    masked = config.mask_sensitive_data()
    assert masked["api_token"] == "***"
    assert masked["personal_token"] == "***"
    assert masked["username"] == "user"
    assert masked["url"] == "https://test.com"
