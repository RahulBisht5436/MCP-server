"""Tavily web search tool exposed via FastMCP."""

import os
from typing import Literal

from dotenv import load_dotenv
from fastmcp import FastMCP
from tavily import AsyncTavilyClient

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

mcp = FastMCP("Tavily Web Search MCP Server")

_client: AsyncTavilyClient | None = None


def _get_client() -> AsyncTavilyClient:
    global _client
    if _client is None:
        if not TAVILY_API_KEY:
            raise RuntimeError(
                "TAVILY_API_KEY is not configured. Add it to your .env file."
            )
        _client = AsyncTavilyClient(api_key=TAVILY_API_KEY)
    return _client


@mcp.tool
async def tavily_web_search(
    query: str,
    search_depth: Literal["basic", "advanced"] = "basic",
    topic: Literal["general", "news", "finance"] = "general",
    max_results: int = 5,
    include_answer: bool = False,
    include_raw_content: bool = False,
    time_range: Literal["day", "week", "month", "year"] | None = None,
    include_domains: list[str] | None = None,
    exclude_domains: list[str] | None = None,
) -> dict:
    """Search the web using the Tavily API.

    Args:
        query: The search query.
        search_depth: Use "advanced" for higher-quality results (uses more credits).
        topic: Search category — general, news, or finance.
        max_results: Number of results to return (1–20).
        include_answer: Include an LLM-generated answer to the query.
        include_raw_content: Include raw page content for each result.
        time_range: Limit results to a recent time window.
        include_domains: Only return results from these domains.
        exclude_domains: Exclude results from these domains.
    """
    if not query.strip():
        raise ValueError("query cannot be empty")

    if not 1 <= max_results <= 20:
        raise ValueError("max_results must be between 1 and 20")

    client = _get_client()

    search_kwargs: dict = {
        "query": query,
        "search_depth": search_depth,
        "topic": topic,
        "max_results": max_results,
        "include_answer": include_answer,
        "include_raw_content": include_raw_content,
    }

    if time_range is not None:
        search_kwargs["time_range"] = time_range
    if include_domains:
        search_kwargs["include_domains"] = include_domains
    if exclude_domains:
        search_kwargs["exclude_domains"] = exclude_domains

    response = await client.search(**search_kwargs)

    results = [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content"),
            "score": item.get("score"),
            "raw_content": item.get("raw_content"),
        }
        for item in response.get("results", [])
    ]

    return {
        "query": query,
        "answer": response.get("answer"),
        "results": results,
        "images": response.get("images", []),
    }
