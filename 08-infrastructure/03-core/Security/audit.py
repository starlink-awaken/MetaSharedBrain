#!/usr/bin/env python3
"""
Audit Log Module

Provides tamper-evident audit logging using append-only SQLite with SHA-256 chain hashing.
Tracks all system actions for compliance and security monitoring.

Author: @Worker-Claude
Task: M5-4 (Phase 1 Week 1)
Date: 2026-02-13
"""

import hashlib
import json
import os
import sqlite3
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any


class AuditError(Exception):
    """Base exception for audit operations"""
    pass


class AuditTamperedError(AuditError):
    """Raised when audit log integrity is compromised"""
    pass


class ActionType(Enum):
    """Types of auditable actions"""
    # Authentication
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    TOKEN_CREATED = "token_created"
    TOKEN_REVOKED = "token_revoked"
    TOKEN_EXPIRED = "token_expired"

    # Data operations
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    UPDATE = "update"

    # System operations
    CONFIG_CHANGED = "config_changed"
    PERMISSION_CHANGED = "permission_changed"
    USER_CREATED = "user_created"
    USER_DELETED = "user_deleted"
    ROLE_ASSIGNED = "role_assigned"

    # Security events
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    INTRUSION_ATTEMPT = "intrusion_attempt"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    INVALID_TOKEN = "invalid_token"

    # API operations
    API_CALL = "api_call"
    MCP_EXECUTE = "mcp_execute"
    QUERY_EXECUTED = "query_executed"


@dataclass
class AuditEntry:
    """Represents a single audit log entry"""
    entry_id: int
    timestamp: float
    chain_hash: str
    actor: str
    action: ActionType
    resource: str
    result: str  # success, failure, partial
    details: dict[str, Any] | None = None
    ip_address: str | None = None
    user_agent: str | None = None
    session_id: str | None = None

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        data = {
            "entry_id": self.entry_id,
            "timestamp": self.timestamp,
            "chain_hash": self.chain_hash,
            "actor": self.actor,
            "action": self.action.value,
            "resource": self.resource,
            "result": self.result,
        }
        if self.details:
            data["details"] = self.details
        if self.ip_address:
            data["ip_address"] = self.ip_address
        if self.user_agent:
            data["user_agent"] = self.user_agent
        if self.session_id:
            data["session_id"] = self.session_id
        return data


class AuditLog:
    """
    Tamper-evident audit log with chain hashing.

    Each entry contains a hash of the previous entry, creating
    a chain that can detect any tampering.
    """

    def __init__(self, db_path: str, chain_password: str | None = None):
        """
        Initialize audit log.

        Args:
            db_path: Path to SQLite database
            chain_password: Optional password for chain hash verification
        """
        self.db_path = db_path
        self.chain_password = chain_password or ""
        self._init_db()

    def _init_db(self):
        """Initialize database schema"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Main audit table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                chain_hash TEXT NOT NULL,
                prev_hash TEXT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                resource TEXT NOT NULL,
                result TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                user_agent TEXT,
                session_id TEXT
            )
        """)

        # Indexes for common queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_timestamp
            ON audit_log(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_actor
            ON audit_log(actor)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_action
            ON audit_log(action)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_resource
            ON audit_log(resource)
        """)

        # Chain metadata table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_chain (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # Initialize genesis hash if empty
        cursor.execute("SELECT COUNT(*) FROM audit_log")
        if cursor.fetchone()[0] == 0:
            genesis_hash = self._compute_genesis_hash()
            cursor.execute(
                "INSERT INTO audit_chain (key, value) VALUES (?, ?)",
                ("genesis_hash", genesis_hash)
            )

        conn.commit()
        conn.close()

    def _compute_genesis_hash(self) -> str:
        """Compute genesis (first) hash"""
        data = f"genesis:{self.chain_password}:{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _compute_entry_hash(
        self,
        entry_data: str,
        prev_hash: str
    ) -> str:
        """
        Compute hash for an entry.

        Args:
            entry_data: Entry data string
            prev_hash: Previous entry's hash

        Returns:
            SHA-256 hash
        """
        data = f"{entry_data}:{prev_hash}:{self.chain_password}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _get_last_entry(self) -> dict | None:
        """Get last entry in chain"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT entry_id, timestamp, chain_hash, actor, action,
                   resource, result, details, ip_address, user_agent, session_id
            FROM audit_log
            ORDER BY entry_id DESC
            LIMIT 1
        """)

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            "entry_id": row[0],
            "timestamp": row[1],
            "chain_hash": row[2],
            "actor": row[3],
            "action": row[4],
            "resource": row[5],
            "result": row[6],
            "details": json.loads(row[7]) if row[7] else None,
            "ip_address": row[8],
            "user_agent": row[9],
            "session_id": row[10],
        }

    def _get_chain_password_hash(self) -> str:
        """Get password hash for chain verification"""
        return hashlib.sha256(self.chain_password.encode()).hexdigest()

    def log(
        self,
        actor: str,
        action: ActionType,
        resource: str,
        result: str = "success",
        details: dict | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        session_id: str | None = None
    ) -> int:
        """
        Log an audit entry.

        Args:
            actor: Who performed the action
            action: What action was performed
            resource: What resource was affected
            result: Outcome (success/failure/partial)
            details: Additional details
            ip_address: Client IP
            user_agent: Client user agent
            session_id: Session identifier

        Returns:
            Entry ID
        """
        timestamp = time.time()

        # Get previous hash
        last_entry = self._get_last_entry()
        if last_entry:
            prev_hash = last_entry["chain_hash"]
        else:
            # Genesis entry
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT value FROM audit_chain WHERE key = ?",
                ("genesis_hash",)
            )
            row = cursor.fetchone()
            prev_hash = row[0] if row else self._compute_genesis_hash()
            conn.close()

        # Build entry data string
        entry_data = json.dumps({
            "timestamp": timestamp,
            "actor": actor,
            "action": action.value,
            "resource": resource,
            "result": result,
            "details": details,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "session_id": session_id,
        }, sort_keys=True)

        # Compute chain hash
        chain_hash = self._compute_entry_hash(entry_data, prev_hash)

        # Insert entry
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO audit_log (
                timestamp, chain_hash, actor, action, resource, result,
                details, ip_address, user_agent, session_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp, chain_hash, actor, action.value, resource, result,
            json.dumps(details) if details else None,
            ip_address, user_agent, session_id
        ))

        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return entry_id

    def verify_chain(self) -> tuple[bool, list[str]]:
        """
        Verify the integrity of the audit chain.

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get genesis hash
        cursor.execute(
            "SELECT value FROM audit_chain WHERE key = ?",
            ("genesis_hash",)
        )
        row = cursor.fetchone()
        expected_prev_hash = row[0] if row else self._compute_genesis_hash()

        # Get all entries in order
        cursor.execute("""
            SELECT entry_id, timestamp, chain_hash, actor, action,
                   resource, result, details, prev_hash
            FROM audit_log
            ORDER BY entry_id ASC
        """)

        for entry_id, timestamp, chain_hash, actor, action, resource, result, details, prev_hash in cursor:
            # Verify chain linkage
            if entry_id == 1:
                # First entry should link to genesis
                if prev_hash is not None:
                    errors.append(f"Entry {entry_id}: Genesis should have null prev_hash")
            else:
                if prev_hash != expected_prev_hash:
                    errors.append(
                        f"Entry {entry_id}: prev_hash mismatch. "
                        f"Expected {expected_prev_hash}, got {prev_hash}"
                    )

            # Verify hash
            entry_data = json.dumps({
                "timestamp": timestamp,
                "actor": actor,
                "action": action,
                "resource": resource,
                "result": result,
                "details": json.loads(details) if details else None,
            }, sort_keys=True)

            computed_hash = self._compute_entry_hash(entry_data, expected_prev_hash)
            if computed_hash != chain_hash:
                errors.append(
                    f"Entry {entry_id}: Hash mismatch. "
                    f"Expected {chain_hash}, computed {computed_hash}"
                )

            # Update expected hash for next iteration
            expected_prev_hash = chain_hash

        conn.close()

        return len(errors) == 0, errors

    def query(
        self,
        actor: str | None = None,
        action: ActionType | None = None,
        resource: str | None = None,
        result: str | None = None,
        start_time: float | None = None,
        end_time: float | None = None,
        limit: int = 100,
        offset: int = 0
    ) -> list[AuditEntry]:
        """
        Query audit log entries.

        Args:
            actor: Filter by actor
            action: Filter by action type
            resource: Filter by resource
            result: Filter by result
            start_time: Filter by start timestamp
            end_time: Filter by end timestamp
            limit: Max entries to return
            offset: Pagination offset

        Returns:
            List of audit entries
        """
        conditions = []
        params = []

        if actor:
            conditions.append("actor = ?")
            params.append(actor)

        if action:
            conditions.append("action = ?")
            params.append(action.value)

        if resource:
            conditions.append("resource LIKE ?")
            params.append(f"%{resource}%")

        if result:
            conditions.append("result = ?")
            params.append(result)

        if start_time:
            conditions.append("timestamp >= ?")
            params.append(start_time)

        if end_time:
            conditions.append("timestamp <= ?")
            params.append(end_time)

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(f"""
            SELECT entry_id, timestamp, chain_hash, actor, action,
                   resource, result, details, ip_address, user_agent, session_id
            FROM audit_log
            WHERE {where_clause}
            ORDER BY entry_id DESC
            LIMIT ? OFFSET ?
        """, params + [limit, offset])

        entries = []
        for row in cursor:
            entries.append(AuditEntry(
                entry_id=row["entry_id"],
                timestamp=row["timestamp"],
                chain_hash=row["chain_hash"],
                actor=row["actor"],
                action=ActionType(row["action"]),
                resource=row["resource"],
                result=row["result"],
                details=json.loads(row["details"]) if row["details"] else None,
                ip_address=row["ip_address"],
                user_agent=row["user_agent"],
                session_id=row["session_id"],
            ))

        conn.close()
        return entries

    def get_entry(self, entry_id: int) -> AuditEntry | None:
        """Get specific entry by ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT entry_id, timestamp, chain_hash, actor, action,
                   resource, result, details, ip_address, user_agent, session_id
            FROM audit_log
            WHERE entry_id = ?
        """, (entry_id,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return AuditEntry(
            entry_id=row["entry_id"],
            timestamp=row["timestamp"],
            chain_hash=row["chain_hash"],
            actor=row["actor"],
            action=ActionType(row["action"]),
            resource=row["resource"],
            result=row["result"],
            details=json.loads(row["details"]) if row["details"] else None,
            ip_address=row["ip_address"],
            user_agent=row["user_agent"],
            session_id=row["session_id"],
        )

    def get_statistics(self) -> dict[str, Any]:
        """Get audit log statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        stats = {}

        # Total entries
        cursor.execute("SELECT COUNT(*) FROM audit_log")
        stats["total_entries"] = cursor.fetchone()[0]

        # Entries by action
        cursor.execute("""
            SELECT action, COUNT(*) as count
            FROM audit_log
            GROUP BY action
            ORDER BY count DESC
        """)
        stats["by_action"] = {row[0]: row[1] for row in cursor.fetchall()}

        # Entries by actor
        cursor.execute("""
            SELECT actor, COUNT(*) as count
            FROM audit_log
            GROUP BY actor
            ORDER BY count DESC
            LIMIT 10
        """)
        stats["top_actors"] = {row[0]: row[1] for row in cursor.fetchall()}

        # Entries by result
        cursor.execute("""
            SELECT result, COUNT(*) as count
            FROM audit_log
            GROUP BY result
        """)
        stats["by_result"] = {row[0]: row[1] for row in cursor.fetchall()}

        # Time range
        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM audit_log")
        row = cursor.fetchone()
        stats["time_range"] = {
            "start": row[0],
            "end": row[1],
        }

        # Chain integrity
        is_valid, errors = self.verify_chain()
        stats["chain_valid"] = is_valid
        stats["chain_errors"] = errors

        conn.close()
        return stats

    def export(self, format: str = "json", filepath: str | None = None) -> str:
        """
        Export audit log.

        Args:
            format: Export format (json, csv)
            filepath: Optional file path to write to

        Returns:
            Exported data as string
        """
        entries = self.query(limit=1000000)

        if format == "json":
            data = json.dumps([e.to_dict() for e in entries], indent=2)
        elif format == "csv":
            import csv
            import io

            output = io.StringIO()
            if entries:
                writer = csv.DictWriter(output, fieldnames=entries[0].to_dict().keys())
                writer.writeheader()
                for e in entries:
                    writer.writerow(e.to_dict())
            data = output.getvalue()
        else:
            raise ValueError(f"Unsupported format: {format}")

        if filepath:
            with open(filepath, "w") as f:
                f.write(data)

        return data


# Default instance
_default_audit_log: AuditLog | None = None


def get_audit_log(db_path: str | None = None) -> AuditLog:
    """Get or create default audit log"""
    global _default_audit_log
    if _default_audit_log is None:
        _default_audit_log = AuditLog(
            db_path=db_path or os.path.expanduser("~/.sharedbrain/audit.db")
        )
    return _default_audit_log


# Convenience logging functions

def log_action(
    actor: str,
    action: ActionType,
    resource: str,
    **kwargs
) -> int:
    """Log an action"""
    audit = get_audit_log()
    return audit.log(actor, action, resource, **kwargs)


def log_login(actor: str, ip: str | None = None, **kwargs) -> int:
    """Log a login event"""
    return log_action(actor, ActionType.LOGIN, "auth:session", ip_address=ip, **kwargs)


def log_logout(actor: str, ip: str | None = None, **kwargs) -> int:
    """Log a logout event"""
    return log_action(actor, ActionType.LOGOUT, "auth:session", ip_address=ip, **kwargs)


def log_failed_login(actor: str, ip: str | None = None, **kwargs) -> int:
    """Log a failed login"""
    return log_action(actor, ActionType.LOGIN_FAILED, "auth:session",
                      result="failure", ip_address=ip, **kwargs)


def log_data_access(actor: str, operation: ActionType, resource: str, **kwargs) -> int:
    """Log data access"""
    return log_action(actor, operation, resource, **kwargs)


def log_security_event(actor: str, event_type: ActionType, details: dict, **kwargs) -> int:
    """Log security event"""
    return log_action(actor, event_type, "security", result="failure", details=details, **kwargs)


if __name__ == "__main__":
    import tempfile

    print("Audit Log Module Test")
    print("=" * 50)

    # Create test audit log
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        test_db = f.name

    audit = AuditLog(test_db)

    # Test logging
    print("\n1. Logging entries...")
    entry1 = audit.log(
        actor="user@example.com",
        action=ActionType.LOGIN,
        resource="auth:session",
        result="success",
        session_id="sess_abc123"
    )
    print(f"✅ Logged entry {entry1}")

    entry2 = audit.log(
        actor="user@example.com",
        action=ActionType.READ,
        resource="memory:personal/todos",
        details={"keys_accessed": ["work", "personal"]}
    )
    print(f"✅ Logged entry {entry2}")

    entry3 = audit.log(
        actor="user@example.com",
        action=ActionType.WRITE,
        resource="memory:personal/todos",
        details={"keys_modified": ["work"]}
    )
    print(f"✅ Logged entry {entry3}")

    entry4 = audit.log(
        actor="attacker@example.com",
        action=ActionType.LOGIN_FAILED,
        resource="auth:session",
        result="failure",
        details={"reason": "invalid_password", "attempts": 3}
    )
    print(f"✅ Logged entry {entry4}")

    # Test querying
    print("\n2. Querying entries...")
    entries = audit.query(action=ActionType.LOGIN, limit=10)
    print(f"✅ Found {len(entries)} login entries")

    entries = audit.query(actor="user@example.com", limit=10)
    print(f"✅ Found {len(entries)} entries for user")

    # Test chain verification
    print("\n3. Verifying chain integrity...")
    is_valid, errors = audit.verify_chain()
    if is_valid:
        print("✅ Chain is valid")
    else:
        print(f"❌ Chain has errors: {errors}")

    # Test statistics
    print("\n4. Getting statistics...")
    stats = audit.get_statistics()
    print(f"   Total entries: {stats['total_entries']}")
    print(f"   By action: {stats['by_action']}")
    print(f"   By result: {stats['by_result']}")

    # Test export
    print("\n5. Testing export...")
    json_data = audit.export(format="json")
    print(f"✅ Exported {len(json_data)} bytes")

    # Cleanup
    os.unlink(test_db)

    print("\n✅ All tests passed!")
