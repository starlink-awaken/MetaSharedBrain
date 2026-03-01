import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

async function main() {
  const transport = new StdioClientTransport({
    command: "node",
    args: ["dist/server.js"],
  });

  const client = new Client(
    {
      name: "test-client",
      version: "1.0.0",
    },
    {
      capabilities: {},
    }
  );

  await client.connect(transport);

  console.log("Connected to server");

  // List tools
  const tools = await client.listTools();
  console.log("Tools:", tools.tools.map((t) => t.name));

  // Call cortex_perceive
  const result = await client.callTool({
    name: "cortex_perceive",
    arguments: {
      query: "Genesis Project",
      depth: "quick",
    },
  });

  console.log("Result:", JSON.stringify(result, null, 2));

  await client.close();
}

main().catch((error) => {
  console.error("Test error:", error);
  process.exit(1);
});
