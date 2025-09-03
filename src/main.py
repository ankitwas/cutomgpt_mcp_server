#!/usr/bin/env python3
"""Main entry point for the Jira MCP Server."""

import asyncio
import logging
import os
import sys
from pathlib import Path

import click
import uvicorn
from dotenv import load_dotenv

from src.server import create_mcp_server
from src.utils.logging import setup_logging
from src.utils.environment import is_env_truthy


def load_environment() -> None:
    """Load environment variables from .env file if it exists."""
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv(env_file, override=True)
    else:
        load_dotenv(override=False)


@click.command()
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Increase verbosity (-v for INFO, -vv for DEBUG)",
)
@click.option(
    "--transport",
    type=click.Choice(["stdio", "sse", "streamable-http"]),
    default="stdio",
    help="Transport type for MCP server",
)
@click.option(
    "--port",
    type=int,
    default=8000,
    help="Port for HTTP transports",
)
@click.option(
    "--host",
    default="0.0.0.0",
    help="Host to bind to for HTTP transports",
)
@click.option(
    "--jira-url",
    help="Jira instance URL",
)
@click.option(
    "--jira-username",
    help="Jira username (for Cloud)",
)
@click.option(
    "--jira-token",
    help="Jira API token (for Cloud) or Personal Access Token (for Server/DC)",
)
@click.option(
    "--read-only",
    is_flag=True,
    help="Enable read-only mode (disable write operations)",
)
def main(
    verbose: int,
    transport: str,
    port: int,
    host: str,
    jira_url: str | None,
    jira_username: str | None,
    jira_token: str | None,
    read_only: bool,
) -> None:
    """Jira MCP Server - AI-powered Jira integration."""
    # Load environment variables
    load_environment()
    
    # Determine logging level
    if verbose == 1:
        log_level = logging.INFO
    elif verbose >= 2:
        log_level = logging.DEBUG
    else:
        if is_env_truthy("MCP_VERY_VERBOSE"):
            log_level = logging.DEBUG
        elif is_env_truthy("MCP_VERBOSE"):
            log_level = logging.INFO
        else:
            log_level = logging.WARNING
    
    # Setup logging
    logger = setup_logging(log_level)
    
    # Override with CLI arguments if provided
    if jira_url:
        os.environ["JIRA_URL"] = jira_url
    if jira_username:
        os.environ["JIRA_USERNAME"] = jira_username
    if jira_token:
        os.environ["JIRA_API_TOKEN"] = jira_token
    if read_only:
        os.environ["READ_ONLY_MODE"] = "true"
    
    # Get final configuration
    final_transport = os.getenv("TRANSPORT", transport).lower()
    final_port = int(os.getenv("PORT", str(port)))
    final_host = os.getenv("HOST", host)
    
    logger.info(f"Starting Jira MCP Server with {final_transport} transport")
    
    try:
        if final_transport == "stdio":
            # Run stdio transport
            asyncio.run(run_stdio_server())
        elif final_transport in ["sse", "streamable-http"]:
            # Run HTTP transport
            run_http_server(final_transport, final_host, final_port, logger)
        else:
            logger.error(f"Unknown transport: {final_transport}")
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)


async def run_stdio_server() -> None:
    """Run the MCP server with stdio transport."""
    server = create_mcp_server()
    await server.run_async(transport="stdio")


def run_http_server(transport: str, host: str, port: int, logger: logging.Logger) -> None:
    """Run the MCP server with HTTP transport."""
    server = create_mcp_server()
    
    # Configure path based on transport
    path = "/sse" if transport == "sse" else "/mcp"
    
    logger.info(f"Starting HTTP server on http://{host}:{port}{path}")
    logger.info(f"API documentation available at http://{host}:{port}/docs")
    
    # Create HTTP app
    app = server.http_app(path=path, transport=transport)
    
    # Run with uvicorn
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info" if logger.level <= logging.INFO else "warning",
    )


if __name__ == "__main__":
    main()
