import os
import sys

# Add required paths
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.abspath(os.path.join(current_dir, "../../../"))

# hybrid-cortex root
cortex_dir = os.path.join(root_dir, "08-infrastructure/02-systems/hybrid-cortex")
# argus root
argus_dir = os.path.join(root_dir, "08-infrastructure/02-systems/argus")

sys.path.append(cortex_dir)
sys.path.append(argus_dir)


def test_curiosity_loop():
    try:
        from hybrid_cortex import HybridCortex

        cortex = HybridCortex(root_dir=root_dir)
        print("HybridCortex Initialized.")

        # Test Query that should trigger curiosity
        # We need a query that will force the engine (mocked) to say "I don't know"
        # Since we are using a real LLM adapter (if available) or mock, we can't easily force it without mocking the engine.
        # But wait, the engine in L3_Reasoning/engine.py calls an adapter.

        # Let's mock the engine's first response to trigger the loop.

        call_count = 0

        def mock_think(query, context=None, mode="intuition"):
            nonlocal call_count
            call_count += 1
            print(f"Mock Think Called: {call_count}")

            if call_count == 1:
                return "I don't know the answer to that specific question."
            else:
                return f"Based on the new research, the answer is: [Simulated Answer from {context.get('sensor_data', 'Unknown')}]"

        cortex.engine.think = mock_think

        print("\n--- Testing Curiosity Loop ---")
        response = cortex.process("What is the secret code?")
        print(f"Final Response: {response}")

        assert call_count == 2
        assert "Simulated Answer" in response

        print("\n[SUCCESS] Curiosity Loop verification passed.")

    except Exception as e:
        print(f"\n[FAILURE] Test failed: {e}")
        raise


if __name__ == "__main__":
    test_curiosity_loop()
