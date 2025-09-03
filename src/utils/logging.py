"""Logging utilities."""

import logging
import sys
from typing import Optional, TextIO


def mask_sensitive(value: Optional[str], show_chars: int = 4) -> str:
    """Mask sensitive data for logging."""
    if not value:
        return "None"
    
    if len(value) <= show_chars:
        return "***"
    
    return f"...{value[-show_chars:]}"


def setup_logging(level: int = logging.WARNING, stream: Optional[TextIO] = None) -> logging.Logger:
    """Setup logging configuration."""
    if stream is None:
        stream = sys.stderr
    
    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Add new handler
    handler = logging.StreamHandler(stream)
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    
    # Return logger for this module
    return logging.getLogger("jira-mcp-server")
