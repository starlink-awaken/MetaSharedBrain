import json
import os
from datetime import datetime


class MemoryBridge:
    def __init__(self, root_dir: str = None):
        self.root_dir = root_dir or os.getcwd()
        # Correctly pointing to 07-memory
        self.memory_path = os.path.join(self.root_dir, "07-memory/05-knowledge/sensor_data")

        # Ensure memory directory exists
        if not os.path.exists(self.memory_path):
            try:
                os.makedirs(self.memory_path, exist_ok=True)
            except OSError:
                print(f"[MemoryBridge] Warning: Could not create memory path: {self.memory_path}")

    def save_knowledge(self, source: str, content: str, metadata: dict = None) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_source = source.replace("://", "_").replace("/", "_").replace(".", "_")
        filename = f"knowledge_{timestamp}_{safe_source[:30]}.md"
        file_path = os.path.join(self.memory_path, filename)

        md_content = f"""---
Type: Knowledge
Source: {source}
Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Metadata: {json.dumps(metadata or {})}
---

# Knowledge from {source}

{content}
"""
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(md_content)
            print(f"[MemoryBridge] Saved knowledge to {file_path}")
            return file_path
        except Exception as e:
            print(f"[MemoryBridge] Error saving knowledge: {e}")
            return ""

    def query(self, query: str) -> str:
        return f"[MemoryBridge] Searching for: {query} (Not implemented)"
