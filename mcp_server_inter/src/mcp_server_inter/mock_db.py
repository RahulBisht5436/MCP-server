"""Mock documentation records stored in a pretend database."""

from typing import TypedDict


class DocumentationRecord(TypedDict):
    id: int
    title: str
    topic: str
    source: str
    content: str
    last_updated: str


MOCK_DOCUMENTATION_DATABASE: list[DocumentationRecord] = [
    {
        "id": 1,
        "title": "What is the Model Context Protocol (MCP)?",
        "topic": "getting-started",
        "source": "modelcontextprotocol.io",
        "content": (
            "MCP is an open-source standard for connecting AI applications to external "
            "systems. It lets agents access data sources, tools, and workflows through "
            "a standardized protocol, similar to how USB-C standardizes device connections."
        ),
        "last_updated": "2026-07-28",
    },
    {
        "id": 2,
        "title": "MCP Architecture Overview",
        "topic": "architecture",
        "source": "modelcontextprotocol.io",
        "content": (
            "MCP follows a client-host-server model. The host coordinates AI capabilities, "
            "clients connect to servers, and servers expose tools, resources, and prompts "
            "that clients can discover and invoke."
        ),
        "last_updated": "2026-07-28",
    },
    {
        "id": 3,
        "title": "Building an MCP Server with the Python SDK",
        "topic": "python-sdk",
        "source": "github.com/modelcontextprotocol/python-sdk",
        "content": (
            "Use the MCP Python SDK to define tools with type hints and docstrings. "
            "The SDK generates schemas automatically and supports stdio, SSE, and "
            "streamable HTTP transports for local and remote deployments."
        ),
        "last_updated": "2026-07-28",
    },
    {
        "id": 4,
        "title": "FastMCP Tool Registration",
        "topic": "fastmcp",
        "source": "gofastmcp.com",
        "content": (
            "FastMCP exposes Python functions as MCP tools using the @mcp.tool decorator. "
            "Function names, type hints, and docstrings become the tool contract that "
            "AI agents use when calling your server."
        ),
        "last_updated": "2026-08-31",
    },
    {
        "id": 5,
        "title": "MCP Tools Specification",
        "topic": "tools",
        "source": "modelcontextprotocol.io",
        "content": (
            "Tools are model-controlled functions exposed by an MCP server. Each tool has "
            "a name, description, and input schema. Clients list available tools and "
            "invoke them with JSON arguments validated against that schema."
        ),
        "last_updated": "2026-07-28",
    },
]
