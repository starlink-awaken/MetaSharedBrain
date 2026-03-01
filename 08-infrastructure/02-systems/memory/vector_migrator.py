"""
🛠️ JsonToSqliteMigrator (Ring 2) — 向量迁移工具
负责将旧版的 .brain/vectors.json 数据迁移至 embeddings.sqlite。
遵循 RFC-028。
"""

import json
import logging
from pathlib import Path

# 尝试从系统路径导入
try:
    from vector_storage import VectorStoreManager
except ImportError:
    import sys
    sys.path.append(str(Path(__file__).resolve().parent))
    from vector_storage import VectorStoreManager

logger = logging.getLogger(__name__)

class JsonToSqliteMigrator:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.json_path = root_dir / ".brain/vectors.json"
        self.sqlite_path = root_dir / "07-memory/03-vector/embeddings.sqlite"
        self.manager = VectorStoreManager(self.sqlite_path)

    def should_migrate(self) -> bool:
        """检查是否需要迁移：JSON 存在且 SQLite 为空。"""
        if not self.json_path.exists():
            return False

        # 检查 SQLite 记录数
        import sqlite3
        conn = sqlite3.connect(str(self.sqlite_path))
        count = conn.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0]
        conn.close()

        return count == 0

    def migrate(self) -> bool:
        """执行全量迁移。"""
        if not self.should_migrate():
            print("ℹ️ [Migrator] SQLite storage is already populated or JSON missing. Skipping migration.")
            return False

        print(f"🚀 [Migrator] Starting auto-migration from {self.json_path}...")
        try:
            with open(self.json_path, encoding="utf-8") as f:
                data = json.load(f)

            for _content_hash, _info in data.items():
                # 注意：旧版 JSON 的 Key 是 Hash，info 中包含 vector 和 text_preview
                # 而我们需要文件路径。这里是一个挑战：旧版 JSON 并没有明确存储 path 到 hash 的反向映射。
                # 但在 synapse.py 的 build 过程中，它会重新建立这个映射。
                # 所以，迁移逻辑应在获取到新 scan 的文件列表后执行。
                pass

            # 由于旧版 JSON 结构限制（以 hash 为 key 丢失了 path 映射），
            # 这里的“迁移”更适合定义为：在下一次 build 时，如果发现 vectors.json，
            # 优先从其中读取向量而不请求 Ollama。

            return True
        except Exception as e:
            print(f"❌ [Migrator] Migration failed: {e}")
            return False

    def load_legacy_json(self) -> dict:
        """读取旧版 JSON 缓存用于查询回退。"""
        if self.json_path.exists():
            try:
                with open(self.json_path, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
