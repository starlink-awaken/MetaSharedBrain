import json
import os
import sys
from typing import Any

# Add Argus path
current_dir = os.path.dirname(os.path.abspath(__file__))
argus_path = os.path.abspath(os.path.join(current_dir, "../"))
if argus_path not in sys.path:
    sys.path.append(argus_path)

from sensors.base import SensorFactory  # noqa: E402


class Argus:
    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}
        self.sensors = {}
        self._init_sensors()

    def _init_sensors(self):
        # Initialize default sensors
        self.sensors["web"] = SensorFactory.get_sensor("web", self.config.get("web_sensor", {}))
        self.sensors["document"] = SensorFactory.get_sensor(
            "document", self.config.get("document_sensor", {})
        )

    def observe(
        self, target: str, sensor_type: str = "web", context: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        if sensor_type not in self.sensors:
            raise ValueError(f"Sensor {sensor_type} not initialized.")

        sensor = self.sensors[sensor_type]
        raw_result = sensor.acquire(target, context)
        normalized_content = sensor.normalize(raw_result.get("content", ""))

        return {
            "sensor": sensor_type,
            "target": target,
            "raw": raw_result,
            "normalized": normalized_content,
        }


if __name__ == "__main__":
    # Quick test
    argus = Argus()
    print("Argus Initialized.")
    result = argus.observe("https://example.com")
    print("Observation Result:", json.dumps(result, indent=2))
