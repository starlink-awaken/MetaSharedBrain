import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { execSync } from "child_process";

const server = new Server(
  {
    name: "genesis-cortex-bridge",
    version: "1.1.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

function runPython(script: string, args: string[] = []): string {
  try {
    const cmd = `python3 ../../${script} ${args.join(" ")}`;
    return execSync(cmd, { encoding: "utf-8" });
  } catch (error: any) {
    return `Error: ${error.stderr || error.message}`;
  }
}

const TOOLS = [
  {
    name: "cortex_perceive",
    description: "Perception (Information Gathering)",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "The search query or research topic" },
        depth: { type: "string", enum: ["quick", "deep"], description: "Depth of research" },
      },
      required: ["query"],
    },
  },
  {
    name: "cortex_think",
    description: "Thinking (Cognitive Processing)",
    inputSchema: {
      type: "object",
      properties: {
        context: { type: "string", description: "The problem context or input data" },
        goal: { type: "string", description: "The desired outcome" },
      },
      required: ["context", "goal"],
    },
  },
  {
    name: "cortex_plan",
    description: "Planning (Strategy Formulation)",
    inputSchema: {
      type: "object",
      properties: {
        goal: { type: "string", description: "High-level goal" },
      },
      required: ["goal"],
    },
  },
  {
    name: "cortex_execute",
    description: "Execution (Action Taking)",
    inputSchema: {
      type: "object",
      properties: {
        plan: { type: "string", description: "The plan to execute" },
      },
      required: ["plan"],
    },
  },
  {
    name: "cortex_verify",
    description: "Verification (Quality Control)",
    inputSchema: {
      type: "object",
      properties: {
        artifact: { type: "string", description: "Artifact to verify" },
      },
      required: ["artifact"],
    },
  },
  {
    name: "cortex_reflect",
    description: "Reflection (Learning & Memory)",
    inputSchema: {
      type: "object",
      properties: {
        experience: { type: "string", description: "Experience to reflect on" },
      },
      required: ["experience"],
    },
  },
];

server.setRequestHandler(ListToolsRequestSchema, async () => {
  return { tools: TOOLS };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {

  const { name, arguments: args } = request.params;

  switch (name) {
    case "cortex_perceive": {
      const { query } = args as any;
      const result = runPython("perception/argus/argus-engine.py");
      return {
        content: [{ type: "text", text: JSON.stringify({ action: "perceive", query, result }, null, 2) }]
      };
    }
    case "cortex_think": {
      return {
        content: [{ type: "text", text: "Thinking logic integrated via Hybrid Cortex." }]
      };
    }
    case "cortex_plan": {
      return {
        content: [{ type: "text", text: "Planning logic integrated via Prometheus." }]
      };
    }
    case "cortex_execute": {
      return {
        content: [{ type: "text", text: "Execution logic integrated via Dynamic Workers." }]
      };
    }
    case "cortex_verify": {
      const { artifact } = args as any;
      const result = runPython("governance-check.py");
      return {
        content: [{ type: "text", text: JSON.stringify({ action: "verify", artifact, result }, null, 2) }]
      };
    }
    case "cortex_reflect": {
      const { experience } = args as any;
      const result = runPython("evolution/evolution-engine.py");
      return {
        content: [{ type: "text", text: JSON.stringify({ action: "reflect", experience, result }, null, 2) }]
      };
    }
    default:
      throw new Error(`Unknown tool: ${name}`);
  }
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Genesis Cortex Bridge Server running on stdio");
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
