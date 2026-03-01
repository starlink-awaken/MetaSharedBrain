import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

# Pathing for V5 Components
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
SOVEREIGN_PATH = ROOT_DIR / "08-infrastructure/02-systems/sovereign"
sys.path.insert(0, str(SOVEREIGN_PATH))

try:
    from visual_aggregator import VisualDataAggregator
    aggregator = VisualDataAggregator()
except ImportError:
    aggregator = None

router = APIRouter(prefix="/api/v5", tags=["v5-sovereign"])

@router.get("/status")
async def get_v5_status() -> dict[str, Any]:
    """Returns the unified V5 sovereign telemetry."""
    if not aggregator:
        raise HTTPException(status_code=503, detail="V5 Visual Aggregator not available.")

    try:
        # Refresh state
        state = aggregator.aggregate_all()
        return state
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.get("/sovereignty")
async def get_sovereignty() -> dict[str, Any]:
    """Returns ZK-PoA sovereignty state."""
    if not aggregator:
        raise HTTPException(status_code=503, detail="V5 Aggregator not available.")
    return aggregator.collect_sovereignty_state()

@router.get("/economy/{agent_id}")
async def get_agent_economy(agent_id: str) -> dict[str, Any]:
    """Returns EU balance and resonance for a specific agent."""
    if not aggregator:
        raise HTTPException(status_code=503, detail="V5 Aggregator not available.")
    return aggregator.collect_economy_state(agent_id)
