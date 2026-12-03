# MCP Starter Server (Python + TypeScript)

Minimal, production-clean **Model Context Protocol (MCP)** starter servers demonstrating the exact `JSON-RPC 2.0` lifecycle (`initialize` -> `tools/list` -> `tools/call`) covered in **EP-01: MCP vs. Traditional APIs**.

## Architecture (`O(N + M)`)

```text
[AI Host: Claude / Cursor / Custom Agent]
                │  JSON-RPC 2.0 (stdio or Streamable HTTP)
                ▼
       [MCP Starter Server]
       ├── tools/list  ──► Dynamic JSON Schema capability discovery
       └── tools/call  ──► Validated execution -> structured tool result
                │
                ▼
     [Postgres / GitHub / Local Filesystem / Internal API]
```

## Quick Start — Python (Zero-Framework Stdio JSON-RPC 2.0)

```bash
cd python_server
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

## Quick Start — TypeScript (`@modelcontextprotocol/sdk`)

```bash
cd typescript_server
npm install
npm run dev
```

## Drop-In Client Config (`mcp.json` for Cursor / Claude Desktop / VS Code)

```json
{
  "mcpServers": {
    "starter-ops": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-starter-server/python_server/server.py"],
      "env": {
        "APP_ENV": "development"
      }
    }
  }
}
```

## Production Hosting Tip
Run local developer tools over `stdio`. When exposing internal SaaS/database MCP servers across your engineering team, switch transport to **Streamable HTTP** behind OAuth 2.1 / short-lived tokens on a dedicated Cloud VPS or container service.
