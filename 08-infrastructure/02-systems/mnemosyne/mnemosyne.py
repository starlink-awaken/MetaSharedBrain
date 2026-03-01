from pathlib import Path
from typing import Any

from .shards import ShardManager


class Mnemosyne:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.shard_manager = ShardManager(root_dir)

    def retrieve(self, query: str, limit: int = 5) -> list[str]:
        results = []
        for _shard_name, shard in self.shard_manager.shards.items():
            filenames = shard.retrieve(query)
            for filename in filenames:
                filepath = shard.path / filename
                try:
                    with open(filepath) as f:
                        content = f.read()
                        results.append(content)
                        if len(results) >= limit:
                            return results
                except Exception as e:
                    print(f"[Mnemosyne] Error reading {filename}: {e}")
        return results

    def store(self, content: str, metadata: dict[str, Any] = None):
        metadata = metadata or {}
        shard_name = metadata.get("shard", "world")
        title = metadata.get("title", "Untitled Memory")
        tags = metadata.get("tags", [])

        self.shard_manager.store(shard_name, title, content, tags)
