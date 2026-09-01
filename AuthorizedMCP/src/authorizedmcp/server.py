"""Entry point for the AuthorizedMCP server."""

from authorizedmcp.tavily import mcp


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
