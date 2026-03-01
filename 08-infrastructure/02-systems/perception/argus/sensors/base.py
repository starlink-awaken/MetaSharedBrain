from abc import ABC, abstractmethod
from typing import Any


class Sensor(ABC):
    def __init__(self, name: str, config: dict[str, Any] = None):
        self.name = name
        self.config = config or {}

    @abstractmethod
    def acquire(self, target: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        pass

    def normalize(self, raw_data: Any) -> str:
        return str(raw_data)


class WebSensor(Sensor):
    def __init__(self, config: dict[str, Any] = None):
        super().__init__("web_sensor", config)
        self.crawler = None
        self._init_crawler()

    def _init_crawler(self):
        try:
            import crawl4ai

            self.crawler = crawl4ai.WebCrawler()
            print(f"[{self.name}] Crawl4AI initialized.")
        except ImportError:
            print(f"[{self.name}] Crawl4AI not found. Falling back to basic fetch.")
            self.crawler = None

    def acquire(self, target: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        print(f"[{self.name}] Acquiring from: {target}")

        if self.crawler:
            return {"source": target, "content": "[Mock] Crawl4AI Content", "metadata": {}}
        else:
            return self._fallback_fetch(target)

    def _fallback_fetch(self, url: str) -> dict[str, Any]:
        try:
            import requests

            response = requests.get(url, timeout=10)
            response.raise_for_status()

            return {
                "source": url,
                "content": response.text[:2000] + "...",
                "metadata": {"status": response.status_code},
            }
        except Exception as e:
            return {"source": url, "error": str(e), "content": ""}


class SensorFactory:
    @staticmethod
    def get_sensor(sensor_type: str, config: dict[str, Any] = None) -> Sensor:
        if sensor_type == "web":
            return WebSensor(config)
        elif sensor_type == "document":
            from sensors.document import DocumentSensor

            return DocumentSensor(config)
        else:
            raise ValueError(f"Unknown sensor type: {sensor_type}")
