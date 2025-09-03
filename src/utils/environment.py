"""Environment variable utilities."""

import os
from typing import List, Optional


def is_env_truthy(var_name: str, default: str = "false") -> bool:
    """Check if environment variable is truthy."""
    value = os.getenv(var_name, default).lower().strip()
    return value in ("true", "1", "yes", "on")


def is_read_only_mode() -> bool:
    """Check if server is in read-only mode."""
    return is_env_truthy("READ_ONLY_MODE")


def get_enabled_tools() -> Optional[List[str]]:
    """Get list of enabled tools from environment."""
    tools_env = os.getenv("ENABLED_TOOLS")
    if not tools_env:
        return None
    
    return [tool.strip() for tool in tools_env.split(",") if tool.strip()]


def get_transport_config() -> tuple[str, str, int]:
    """Get transport configuration."""
    transport = os.getenv("TRANSPORT", "stdio").lower()
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    
    return transport, host, port
