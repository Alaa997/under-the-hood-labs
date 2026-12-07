"""
Minimal, runnable Model Context Protocol (MCP) Server over stdio (JSON-RPC 2.0).
Demonstrates: initialize, tools/list, and tools/call with strict argument validation.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from typing import Any

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "mcp-starter-python", "version": "1.0.0"}

TOOLS_SCHEMA = [
    {
        "name": "query_service_health",
        "description": "Inspect real-time health latency and error rate for a named backend service.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "service": {
                    "type": "string",
                    "enum": ["postgres-primary", "github-sync", "slack-notifier"],
                    "description": "Target backend service identifier.",
                }
            },
            "required": ["service"],
            "additionalProperties": False,
        },
    },
    {
        "name": "estimate_integration_savings",
        "description": "Compare O(N x M) custom API wrappers against O(N + M) standardized MCP connectors.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ai_clients": {"type": "integer", "minimum": 1},
                "backend_tools": {"type": "integer", "minimum": 1},
            },
            "required": ["ai_clients", "backend_tools"],
            "additionalProperties": False,
        },
    },
]


def _handle_tool_call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "query_service_health":
        service = arguments.get("service", "")
        metrics = {
            "postgres-primary": {"status": "healthy", "p95_ms": 1.4, "connections": 42},
            "github-sync": {"status": "healthy", "p95_ms": 38.2, "rate_limit_remaining": 4812},
            "slack-notifier": {"status": "healthy", "p95_ms": 61.0, "queue_depth": 0},
        }
        if service not in metrics:
            return {"isError": True, "content": [{"type": "text", "text": f"Unknown service: {service}"}]}
        payload = {"service": service, "checked_at_utc": datetime.now(timezone.utc).isoformat(), **metrics[service]}
        return {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]}

    if name == "estimate_integration_savings":
        n = int(arguments["ai_clients"])
        m = int(arguments["backend_tools"])
        legacy_wrappers = n * m
        mcp_connectors = n + m
        payload = {
            "ai_clients_N": n,
            "backend_tools_M": m,
            "legacy_N_x_M_wrappers": legacy_wrappers,
            "mcp_N_plus_M_connectors": mcp_connectors,
            "wrappers_eliminated": max(0, legacy_wrappers - mcp_connectors),
        }
        return {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]}

    return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        result = {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        result = {"tools": TOOLS_SCHEMA}
    elif method == "tools/call":
        result = _handle_tool_call(params.get("name", ""), params.get("arguments") or {})
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> None:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            request = json.loads(raw)
            response = handle_request(request)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
