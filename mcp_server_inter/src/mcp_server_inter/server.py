"""FastMCP server that returns mocked documentation from a database."""

from mcp.server.fastmcp import FastMCP

from mcp_server_inter.mock_db import MOCK_DOCUMENTATION_DATABASE, DocumentationRecord

mcp = FastMCP("Documentation Database MCP Server")


@mcp.tool()
def get_documentatio_from_database(
    doc_id: int | None = None,
    topic: str | None = None,
) -> list[DocumentationRecord]:
    """Return mocked documentation records from the database.

    Args:
        doc_id: Optional document ID to fetch a single record.
        topic: Optional topic filter, such as getting-started or python-sdk.
    """
    records = MOCK_DOCUMENTATION_DATABASE

    if doc_id is not None:
        records = [record for record in records if record["id"] == doc_id]

    if topic is not None:
        records = [record for record in records if record["topic"] == topic]

    return records


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
