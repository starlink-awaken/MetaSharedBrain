import asyncio
import json
import logging
import os
import sys

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Add cortex parent to sys.path
# Current file: .../ui-1/api/routers/chat.py
# Target: .../02-systems/cortex/hybrid/router.py
_systems_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if _systems_dir not in sys.path:
    sys.path.insert(0, _systems_dir)

try:
    from cortex.hybrid.router import ModelRouter
except ImportError as e:
    logging.getLogger(__name__).warning(f"ModelRouter unavailable: {e}")
    ModelRouter = None

router = APIRouter()

# Global ModelRouter instance (lazy init on first use)
router_instance = ModelRouter() if ModelRouter is not None else None


class ChatRequest(BaseModel):
    message: str


@router.post("/api/chat")
async def chat(payload: ChatRequest):
    """
    SSE Chat endpoint: streams LLM response via ModelRouter.
    Accepts {"message": "user query"} and returns text/event-stream.
    """

    async def generate():
        if not payload.message.strip():
            yield f"data: {json.dumps({'type': 'error', 'content': 'Empty message'})}\n\n"
            return

        if router_instance is None:
            yield f"data: {json.dumps({'type': 'error', 'content': 'ModelRouter not available'})}\n\n"
            return

        # Opening event
        yield f"data: {json.dumps({'type': 'start', 'content': ''})}\n\n"

        try:
            # Stream LLM response chunks via ModelRouter
            for chunk in router_instance.route_stream(payload.message):
                if chunk:
                    yield f"data: {json.dumps({'type': 'token', 'content': chunk})}\n\n"
                    await asyncio.sleep(0)  # yield control to event loop
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

        # Done event
        yield f"data: {json.dumps({'type': 'done', 'content': ''})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
