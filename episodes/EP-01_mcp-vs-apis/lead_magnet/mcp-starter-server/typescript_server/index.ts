import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({
  name: "mcp-starter-typescript",
  version: "1.0.0",
});

server.tool(
  "query_postgres_metrics",
  "Return live latency and active connection stats for a database cluster.",
  {
    cluster: z.enum(["primary", "read-replica"]).describe("Target database cluster"),
  },
  async ({ cluster }) => {
    const snapshot =
      cluster === "primary"
        ? { cluster, status: "healthy", p95_ms: 1.4, active_connections: 42 }
        : { cluster, status: "healthy", p95_ms: 0.9, active_connections: 19 };

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(snapshot, null, 2),
        },
      ],
    };
  }
);

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch((err) => {
  console.error("MCP server fatal error:", err);
  process.exit(1);
});
