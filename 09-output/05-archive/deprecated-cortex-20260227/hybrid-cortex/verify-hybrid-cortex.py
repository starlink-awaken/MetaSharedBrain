import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.append(ROOT_DIR)

from hybrid_cortex import HybridCortex  # noqa: E402


def test_hybrid_cortex():
    print("Testing Hybrid Cortex...")

    cortex = HybridCortex(ROOT_DIR)

    print("\n--- Test 1: Simple Query ---")
    response = cortex.process("What is the capital of France?")
    print(f"Response: {response}")

    print("\n--- Test 2: Complex Query ---")
    response = cortex.process(
        "Explain why the sky is blue and how it relates to Rayleigh scattering."
    )
    print(f"Response: {response}")

    print("\n--- Test 3: Privacy Query ---")
    response = cortex.process("My secret password is 12345.", context={"privacy": "high"})
    print(f"Response: {response}")

    print("\n--- Test 4: Flow Query (Reasoning) ---")
    response = cortex.process(
        "Execute test reasoning", context={"playbook": "test-reasoning"}, mode="flow"
    )
    print(f"Response: {response}")

    print("\n--- Test 5: Memory Storage ---")
    cortex.engine.memory.store("This is a test memory.", {"tags": ["test"]})

    print("\n--- Test 6: Memory Retrieval ---")
    memories = cortex.engine.memory.retrieve("test")
    print(f"Retrieved: {memories}")


if __name__ == "__main__":
    test_hybrid_cortex()
