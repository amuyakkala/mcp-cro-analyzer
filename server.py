from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from src.api import analyze_batch, analyze_single_url
from src.utils import logger

server = FastMCP(
    name="CRO MCP Server",
    instructions="Fetch a web page, compute CRO metrics, and return three actionable issues.",
)


@server.tool(name="analyze_url", description="Analyze a single URL and return CRO issues + metrics.")
async def analyze_url(url: str) -> dict[str, Any]:
    """Expose single-page CRO analysis as an MCP tool."""
    if not url or not isinstance(url, str):
        raise ValueError("url must be a non-empty string")

    logger.info(f"[MCP] analyze_url → {url}")
    return await analyze_single_url(url)


@server.tool(name="analyze_urls", description="Batch analyze multiple URLs.")
async def analyze_urls(urls: list[str]) -> list[dict[str, Any]]:
    """Expose batch CRO analysis as an MCP tool."""
    if not isinstance(urls, list):
        raise ValueError("urls must be a list of URL strings")

    normalized = [u.strip() for u in urls if isinstance(u, str) and u.strip()]
    if not normalized:
        raise ValueError("Provide at least one valid URL")

    logger.info(f"[MCP] analyze_urls → {len(normalized)} URLs")
    return await analyze_batch(normalized)


if __name__ == "__main__":
    server.run()  # start JSON-RPC over stdio

