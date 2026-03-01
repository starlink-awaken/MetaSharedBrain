from typing import Any

from sensors.base import Sensor


class DocumentSensor(Sensor):
    def __init__(self, config: dict[str, Any] = None):
        super().__init__("document_sensor", config)
        self.docling = None
        self._init_docling()

    def _init_docling(self):
        try:
            import docling.document_converter as docling

            self.docling = docling.DocumentConverter()
            print(f"[{self.name}] Docling initialized.")
        except ImportError:
            print(f"[{self.name}] Docling not found. Falling back to basic text extraction.")
            self.docling = None

    def acquire(self, target: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        print(f"[{self.name}] Acquiring from document: {target}")

        if self.docling:
            return {"source": target, "content": "[Mock] Docling Content", "metadata": {}}
        else:
            return self._fallback_extract(target)

    def _fallback_extract(self, file_path: str) -> dict[str, Any]:
        try:
            with open(file_path, encoding="utf-8", errors="ignore") as f:
                content = f.read()
            return {
                "source": file_path,
                "content": content[:2000] + "...",
                "metadata": {"fallback": True},
            }
        except Exception as e:
            return {"source": file_path, "error": str(e), "content": ""}
