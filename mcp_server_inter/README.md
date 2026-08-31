# Documentation Database MCP Server

A [FastMCP](https://gofastmcp.com/) server that exposes mocked documentation records from a pretend database.

## Tool

- `get_documentatio_from_database` — returns mocked MCP documentation records
  - `doc_id` (optional): fetch one record by ID
  - `topic` (optional): filter by topic such as `getting-started` or `python-sdk`

## Run locally

From this directory:

```bash
uv run mcp-server-inter
```

Or with the FastMCP CLI:

```bash
uv run fastmcp run src/mcp_server_inter/server.py
```

For HTTP transport:

```bash
uv run fastmcp run src/mcp_server_inter/server.py --transport http --port 8000
```

## Cursor configuration

Add this to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "documentation-database": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\Users\\rahul\\OneDrive\\Documents\\GitHub\\MCP\\MCP-server\\mcp_server_inter",
        "run",
        "mcp-server-inter"
      ]
    }
  }
}
```
