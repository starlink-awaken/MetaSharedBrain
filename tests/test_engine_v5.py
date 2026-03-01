import asyncio
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

try:
    from agentic.engine import AgenticWorkflowEngine  # noqa: E402
except (ImportError, ModuleNotFoundError):
    AgenticWorkflowEngine = None  # type: ignore[assignment,misc]


async def main():
    engine = AgenticWorkflowEngine()
    print(f"V5 Enabled: {engine.v5_memory is not None}")

    # Give the agent some EU so it doesn't fail the stake
    engine.nectar.mint(engine.worker_id, 100.0)

    task = {"description": "Test V5 Engine", "trace_id": "test-trace-123"}

    async def mock_execute(task):
        print(f"Mock executing task with hybrid prompt: {task.get('_v5_hybrid_prompt')[:50]}...")
        return {"status": "success", "result": "mocked"}

    engine.react_loop.execute = mock_execute

    result = await engine.run_task(task)
    print(f"Result: {result}")
    print(f"Residuals extracted: {result.get('_v5_residuals')}")

    # Check EU balance
    res = engine.v5_memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (engine.worker_id,))
    print(f"Final EU Balance: {res[0]['eu_balance']}")

if __name__ == "__main__":
    asyncio.run(main())
