"""Jira configuration management."""

import os
from typing import Optional
from dataclasses import dataclass


@dataclass
class JiraConfig:
    """Configuration for Jira connection."""
    
    url: str
    username: Optional[str] = None
    api_token: Optional[str] = None
    personal_token: Optional[str] = None
    ssl_verify: bool = True
    projects_filter: Optional[list[str]] = None
    
    @classmethod
    def from_env(cls) -> "JiraConfig":
        """Create configuration from environment variables."""
        url = os.getenv("JIRA_URL")
        if not url:
            raise ValueError("JIRA_URL environment variable is required")
        
        # Remove trailing slash
        url = url.rstrip("/")
        
        # Get authentication details
        username = os.getenv("JIRA_USERNAME")
        api_token = os.getenv("JIRA_API_TOKEN")
        personal_token = os.getenv("JIRA_PERSONAL_TOKEN")
        
        # SSL verification
        ssl_verify = os.getenv("JIRA_SSL_VERIFY", "true").lower() == "true"
        
        # Projects filter
        projects_filter = None
        projects_env = os.getenv("JIRA_PROJECTS_FILTER")
        if projects_env:
            projects_filter = [p.strip() for p in projects_env.split(",") if p.strip()]
        
        return cls(
            url=url,
            username=username,
            api_token=api_token,
            personal_token=personal_token,
            ssl_verify=ssl_verify,
            projects_filter=projects_filter,
        )
    
    def is_configured(self) -> bool:
        """Check if authentication is properly configured."""
        # Either username/api_token or personal_token should be provided
        return bool(
            (self.username and self.api_token) or self.personal_token
        )
    
    def get_auth_header(self) -> dict[str, str]:
        """Get authentication headers."""
        if self.personal_token:
            return {"Authorization": f"Bearer {self.personal_token}"}
        elif self.username and self.api_token:
            import base64
            credentials = f"{self.username}:{self.api_token}"
            encoded = base64.b64encode(credentials.encode()).decode()
            return {"Authorization": f"Basic {encoded}"}
        else:
            raise ValueError("No valid authentication method configured")
    
    def mask_sensitive_data(self) -> dict:
        """Return config with sensitive data masked for logging."""
        return {
            "url": self.url,
            "username": self.username,
            "api_token": "***" if self.api_token else None,
            "personal_token": "***" if self.personal_token else None,
            "ssl_verify": self.ssl_verify,
            "projects_filter": self.projects_filter,
        }
