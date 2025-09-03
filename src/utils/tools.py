"""Tool utilities and decorators."""

import logging
from functools import wraps
from typing import Any, Callable, Dict, List, Optional

from src.jira.client import JiraClient
from src.server import ServerContext

logger = logging.getLogger(__name__)


def require_jira_client(func: Callable) -> Callable:
    """Decorator to ensure Jira client is available."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # The first argument should be the context from FastMCP
        if not args:
            raise ValueError("No context provided to tool")
        
        # Get context (this comes from FastMCP's dependency injection)
        context = args[0]
        if not isinstance(context, ServerContext):
            raise ValueError("Invalid context type")
        
        if not context.jira_client:
            raise ValueError("Jira client not available - check configuration")
        
        # Pass the client as the first argument, followed by the input data
        return await func(context.jira_client, *args[1:], **kwargs)
    
    return wrapper


def should_include_tool(tool_name: str, enabled_tools: Optional[List[str]]) -> bool:
    """Check if a tool should be included based on enabled tools filter."""
    if not enabled_tools:
        return True  # No filter means all tools are enabled
    
    return tool_name in enabled_tools


def format_jira_issue(issue_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format Jira issue data for consistent output."""
    fields = issue_data.get("fields", {})
    rendered_fields = issue_data.get("renderedFields", {})
    
    # Extract assignee information
    assignee = fields.get("assignee")
    assignee_info = None
    if assignee:
        assignee_info = {
            "name": assignee.get("name"),
            "display_name": assignee.get("displayName"),
            "email": assignee.get("emailAddress"),
        }
    
    # Extract reporter information
    reporter = fields.get("reporter")
    reporter_info = None
    if reporter:
        reporter_info = {
            "name": reporter.get("name"),
            "display_name": reporter.get("displayName"),
            "email": reporter.get("emailAddress"),
        }
    
    # Extract project information
    project = fields.get("project", {})
    project_info = {
        "key": project.get("key"),
        "name": project.get("name"),
    }
    
    # Extract issue type
    issue_type = fields.get("issuetype", {})
    issue_type_info = {
        "name": issue_type.get("name"),
        "icon_url": issue_type.get("iconUrl"),
    }
    
    # Extract status
    status = fields.get("status", {})
    status_info = {
        "name": status.get("name"),
        "category": status.get("statusCategory", {}).get("name"),
    }
    
    # Extract priority
    priority = fields.get("priority")
    priority_info = None
    if priority:
        priority_info = {
            "name": priority.get("name"),
            "icon_url": priority.get("iconUrl"),
        }
    
    formatted_issue = {
        "key": issue_data.get("key"),
        "id": issue_data.get("id"),
        "summary": fields.get("summary"),
        "description": rendered_fields.get("description") or fields.get("description"),
        "project": project_info,
        "issue_type": issue_type_info,
        "status": status_info,
        "priority": priority_info,
        "assignee": assignee_info,
        "reporter": reporter_info,
        "created": fields.get("created"),
        "updated": fields.get("updated"),
        "labels": fields.get("labels", []),
        "components": [comp.get("name") for comp in fields.get("components", [])],
        "fix_versions": [ver.get("name") for ver in fields.get("fixVersions", [])],
        "url": f"{issue_data.get('self', '').split('/rest/api')[0]}/browse/{issue_data.get('key')}",
    }
    
    # Add comments if available
    comments = fields.get("comment")
    if comments and comments.get("comments"):
        formatted_comments = []
        for comment in comments["comments"][-5:]:  # Last 5 comments
            author = comment.get("author", {})
            formatted_comments.append({
                "id": comment.get("id"),
                "author": {
                    "name": author.get("name"),
                    "display_name": author.get("displayName"),
                },
                "body": comment.get("body"),
                "created": comment.get("created"),
                "updated": comment.get("updated"),
            })
        formatted_issue["recent_comments"] = formatted_comments
    
    return formatted_issue
