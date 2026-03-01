"""
SharedBrain Unified API Gateway - v2.9.0 (Real-time Telemetry)
Implementing SSE proxy for the Context Bus.
"""

# Load environment variables from .env file (before other imports)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, rely on system env vars


import asyncio
import logging
import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Pathing for ILS and Memory
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/04-operators/os-proxy"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.insert(0, str(ROOT_DIR / "_brain"))
sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("neural-gateway")

from routers import chat, knowledge, ops, v5_sovereign  # noqa: E402

app = FastAPI(title="SharedBrain Neural API Gateway v2.9.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)
app.include_router(knowledge.router)
app.include_router(ops.router)
app.include_router(v5_sovereign.router)


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(ops.bus_observer_task())

    # Trigger initial Squad Orchestration
    try:
        from event_bus.squads.orchestrator import SquadOrchestrator

        orch = SquadOrchestrator()
        orch.run_cycle()
    except Exception as e:
        logger.error(f"Initial orchestration failed: {e}")


if __name__ == "__main__":
    import uvicorn

    os.system("lsof -i :8000 | awk 'NR!=1 {print $2}' | xargs kill -9 2>/dev/null || true")
    uvicorn.run(app, host="0.0.0.0", port=8000)
