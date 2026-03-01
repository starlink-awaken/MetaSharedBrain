import os
import sqlite3


class MultiDBRouter:
    """
    Multi-DB Router for Hive-Cortex Implementation.

    Usage:
        router = MultiDBRouter(manifest_path="05-actors/06-hci/avatar-prime.md")
        conn = router.get_connection("private")
        cursor = conn.cursor()
        cursor.execute("SELECT ...")
    """

    def __init__(self, manifest_path: str):
        self.manifest_path = manifest_path
        self.connections: dict[str, sqlite3.Connection] = {}
        self.db_mapping = self._parse_manifest()

    def _parse_manifest(self) -> dict[str, str]:
        """Parses the YAML frontmatter and Memory-Scope section of the manifest."""
        if not os.path.exists(self.manifest_path):
            raise FileNotFoundError(f"Manifest not found: {self.manifest_path}")

        with open(self.manifest_path) as f:
            content = f.read()

        # Extract memory scope logic (simplified for prototype)
        mapping = {}
        if "Private Memory" in content:
            # Extract path between backticks
            parts = content.split("Private Memory")[1].split("`")
            if len(parts) > 1:
                mapping["private"] = parts[1]
        if "Shared Memory" in content:
            parts = content.split("Shared Memory")[1].split("`")
            if len(parts) > 1:
                mapping["shared"] = parts[1]
        if "Domain Access" in content:
            parts = content.split("Domain Access")[1].split("`")
            if len(parts) > 1:
                mapping["domain_pattern"] = parts[1]

        return mapping

    def get_connection(self, db_type: str) -> sqlite3.Connection:
        """Returns a thread-safe connection to the requested database."""
        if db_type not in self.db_mapping and db_type != "shared":
            raise PermissionError(f"Access denied to database type: {db_type}")

        db_path = self.db_mapping.get(db_type)
        if not db_path:
            raise ValueError(f"No path defined for database type: {db_type}")

        # Ensure absolute path or relative to project root
        # In this environment, we use the workdir as base
        full_path = os.path.abspath(db_path)

        if db_type not in self.connections:
            # Ensure directory exists
            os.makedirs(os.path.dirname(full_path), exist_ok=True)

            # Connect with WAL mode for concurrency
            conn = sqlite3.connect(full_path, check_same_thread=False)
            conn.execute("PRAGMA journal_mode=WAL;")
            self.connections[db_type] = conn

        return self.connections[db_type]

    def close_all(self):
        for conn in self.connections.values():
            conn.close()
        self.connections.clear()
