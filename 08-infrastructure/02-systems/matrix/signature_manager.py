import ast
import hashlib
import json
import os
import sqlite3
from typing import Any


class SignatureManager:
    """
    RFC-006 Implementation: Build Semantic Signature Database in Matrix.
    Stores and validates AST-based logic signatures to detect side-effects.
    """

    def __init__(self, db_path: str = "08-infrastructure/02-systems/matrix/db/logic_signatures.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initializes the signature database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS signatures (
                    id TEXT PRIMARY KEY,
                    source_hash TEXT,
                    semantic_intent TEXT,
                    side_effects TEXT,
                    risk_score REAL,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def extract_signature(self, source_code: str) -> dict[str, Any]:
        """Extracts a logic signature from source code using AST."""
        tree = ast.parse(source_code)
        side_effects = []

        for node in ast.walk(tree):
            # Detect mutation calls
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in ["open", "write", "remove", "system", "run"]:
                    side_effects.append({"type": "io_mutation", "target": node.func.id})

            # Detect sensitive imports
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                modules = (
                    [n.name for n in node.names] if isinstance(node, ast.Import) else [node.module]
                )
                for mod in modules:
                    if mod in ["os", "subprocess", "socket"]:
                        side_effects.append({"type": "sensitive_import", "module": mod})

        # Calculate semantic hash
        source_hash = hashlib.sha256(source_code.encode()).hexdigest()

        return {
            "source_hash": source_hash,
            "side_effects": side_effects,
            "risk_score": 0.5 if side_effects else 0.0,
            "semantic_intent": "mutation_op" if side_effects else "pure_logic",
        }

    def register_signature(self, signature: dict[str, Any], status: str = "pending"):
        """Registers a new signature in the database."""
        sig_id = f"sig_{signature['source_hash'][:8]}"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO signatures (id, source_hash, semantic_intent, side_effects, risk_score, status) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    sig_id,
                    signature["source_hash"],
                    signature["semantic_intent"],
                    json.dumps(signature["side_effects"]),
                    signature["risk_score"],
                    status,
                ),
            )
            conn.commit()
        return sig_id

    def verify_logic(self, source_code: str) -> bool:
        """Verifies if the code logic matches a known safe signature."""
        source_hash = hashlib.sha256(source_code.encode()).hexdigest()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT status FROM signatures WHERE source_hash = ?", (source_hash,)
            )
            result = cursor.fetchone()
            if result and result[0] == "approved":
                return True
        return False
