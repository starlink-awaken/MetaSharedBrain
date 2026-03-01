import os
import sys

# Add necessary paths
sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "08-infrastructure/02-systems/matrix"))
sys.path.append(os.path.join(os.getcwd(), "10-support/03-bridge"))

from graph_db import MatrixGraphDB
from prompt_assembler import PromptAssembler
from spreading_activation import SpreadingActivation


def test_integration():
    print("🧪 Starting Epoch Beta Integration Test...")

    # 1. Test Graph Memory
    db = MatrixGraphDB()
    engine = SpreadingActivation(db)

    node_id = db.add_node("episodic", "Initial Integration Test", metadata={"iteration": 2})
    db.add_node("semantic", "Concept: Integrated Cognition")

    results = engine.activate([(node_id, 1.0)])
    print(f"✅ Matrix-Graph: Recalled {len(results)} nodes.")

    # 2. Test Prompt Assembler
    assembler = PromptAssembler()
    prompt = assembler.assemble([], "Verify integration")
    if "SYSTEM CONSTITUTION" in prompt and "Initial Integration Test" not in prompt: # It shouldn't be in prompt yet as it's not in history
        print("✅ Prompt Assembler: Cache-aware prefix generated.")

    # 3. Test PARA structure
    if os.path.exists("06-context/20-projects/todos/GLOBAL_TODO.md"):
        print("✅ PARA Structure: GLOBAL_TODO found in new location.")
    else:
        print("❌ PARA Structure: GLOBAL_TODO MISSING!")

    print("🚀 Integration Test Complete.")

if __name__ == "__main__":
    test_integration()
