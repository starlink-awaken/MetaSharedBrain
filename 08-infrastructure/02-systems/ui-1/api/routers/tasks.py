import os
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/tasks", tags=["tasks"])

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../"))
TODO_FILE = Path(ROOT_DIR) / "05-actors/04-tasks/global-todo.md"


@router.get("/")
async def get_tasks():
    if not TODO_FILE.exists():
        raise HTTPException(status_code=404, detail="Global todo file not found")

    with open(TODO_FILE) as f:
        content = f.read()

    return {"content": content}


@router.post("/")
async def update_tasks(content: str):
    if not TODO_FILE.exists():
        raise HTTPException(status_code=404, detail="Global todo file not found")

    with open(TODO_FILE, "w") as f:
        f.write(content)

    return {"status": "updated"}
