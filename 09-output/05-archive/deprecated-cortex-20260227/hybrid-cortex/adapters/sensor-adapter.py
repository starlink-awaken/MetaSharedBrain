import os
import sys
from typing import Any

# Add Argus path
current_dir = os.path.dirname(os.path.abspath(__file__))
# current_dir = .../hybrid-cortex/adapters
# argus = .../hybrid-cortex/../argus -> .../02-systems/argus
argus_path = os.path.abspath(os.path.join(current_dir, "../../argus"))
if argus_path not in sys.path:
    sys.path.append(argus_path)

try:
    from main import Argus

    HAS_ARGUS = True
except ImportError:
    HAS_ARGUS = False
    print(f"Argus module not found at {argus_path}. Sensor capabilities disabled.")

# Add Memory path
# current_dir = .../hybrid-cortex/adapters
# memory = .../hybrid-cortex/L2_Memory
memory_bridge_path = os.path.abspath(os.path.join(current_dir, "../L2_Memory"))
if memory_bridge_path not in sys.path:
    sys.path.append(memory_bridge_path)

try:
    from bridge import MemoryBridge

    HAS_MEMORY = True
except ImportError:
    HAS_MEMORY = False
    print(f"MemoryBridge module not found at {memory_bridge_path}.")


class SensorAdapter:
    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}
        self.argus = None
        self.memory_bridge = None

        if HAS_ARGUS:
            self.argus = Argus(self.config)

        if HAS_MEMORY:
            # Assume we are in .../hybrid-cortex/adapters
            # Root is .../SharedBrain
            # .../adapters -> .../hybrid-cortex -> .../02-systems -> .../08-infrastructure -> .../SharedBrain
            root_dir = os.path.abspath(os.path.join(current_dir, "../../../../"))
            self.memory_bridge = MemoryBridge(root_dir)

    def acquire_knowledge(self, target: str, sensor_type: str = "web") -> str:
        if not self.argus:
            return (
                f"Error: Argus sensor layer not available. Cannot acquire knowledge from {target}."
            )

        try:
            result = self.argus.observe(target, sensor_type)
            content = result.get("normalized", "")
            raw_meta = result.get("raw", {}).get("metadata", {})

            # Auto-save to memory
            if self.memory_bridge:
                saved_path = self.memory_bridge.save_knowledge(
                    source=target,
                    content=content,
                    metadata={"sensor": sensor_type, "raw_metadata": raw_meta},
                )
                return f"Acquired from {target} and saved to {saved_path}"
            else:
                return f"Acquired from {target} (Memory unavailable):\n\n{content[:500]}..."

        except Exception as e:
            return f"Error acquiring knowledge: {str(e)}"
