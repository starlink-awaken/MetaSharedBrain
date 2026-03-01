import subprocess
from typing import Any


def synapse_processor(context: dict[str, Any]) -> dict[str, Any]:
    query = context.get("query", "")
    if not query:
        return context

    try:
        cmd = ["python3", "10-support/01-scripts/synapse.py", "retrieve", "--task", query]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)

        if result.returncode == 0:
            context["synapse_context"] = result.stdout.strip()

            if "_contract.md" in result.stdout:
                context["has_contract"] = True
    except Exception as e:
        print(f"[SynapseProcessor] Error: {e}")
        context["synapse_error"] = str(e)

    return context
