import logging

from fastapi import APIRouter, HTTPException
from synapse import search_knowledge

router = APIRouter()
logger = logging.getLogger("neural-gateway")


@router.get("/api/knowledge")
async def knowledge(query: str = ""):
    if not query:
        raise HTTPException(status_code=400, detail="Query parameter is required")
    try:
        result = search_knowledge(query)
        return {"results": result.get("results", []), "query": result.get("query", query)}
    except Exception as e:
        logger.error(f"Knowledge search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Knowledge search error: {str(e)}") from e
