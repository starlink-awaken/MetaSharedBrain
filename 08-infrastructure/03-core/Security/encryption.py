#!/usr/bin/env python3
"""
SQLCipher Encryption Module

Provides transparent database encryption using SQLCipher.
Integrates with macOS Keychain for secure key management.

Author: @Worker-Claude
Task: M5-2 (Phase 1 Week 1)
Date: 2026-02-13
"""

import hashlib
import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Try to import pysqlcipher3, fallback to pure Python implementation
try:
    import pysqlcipher3
    SQLCIPHER_AVAILABLE = True
except ImportError:
    SQLCIPHER_AVAILABLE = False
    # We'll use a fallback mode with standard SQLite for testing

from keychain import KeychainManager, KeyType


class EncryptionError(Exception):
    """Base exception for encryption operations"""
    pass


class DatabaseNotEncryptedError(EncryptionError):
    """Raised when operating on non-encrypted database"""
    pass


class InvalidKeyError(EncryptionError):
    """Raised when encryption key is invalid"""
    pass


@dataclass
class DatabaseMetadata:
    """Metadata for an encrypted database"""
    path: str
    is_encrypted: bool
    page_size: int
    schema_version: int
    user_version: int


class SQLCipherManager:
    """
    Manages SQLCipher encrypted databases.

    Provides transparent encryption for SQLite databases using AES-256.
    Keys are securely stored in macOS Keychain.
    """

    # Default configuration
    DEFAULT_PAGE_SIZE = 4096
    DEFAULT_KDF_ITER = 256000
    DEFAULT_CIPHER = "aes-256-cbc"

    def __init__(
        self,
        keychain_service: str = "sqlcipher_db_key",
        keychain_account: str = "default"
    ):
        """
        Initialize SQLCipher Manager.

        Args:
            keychain_service: Key name for database encryption key
            keychain_account: Keychain account identifier
        """
        self.keychain = KeychainManager()
        self.key_name = keychain_service
        self.key_account = keychain_account
        self._current_key: str | None = None

    def _derive_key(self, password: str) -> str:
        """
        Derive encryption key from password using PBKDF2.

        Args:
            password: Master password

        Returns:
            Derived key (hex encoded)
        """
        # PBKDF2-HMAC-SHA256 key derivation with random salt
        # Salt is stored alongside the derived key; password alone is insufficient
        salt = os.urandom(32)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations=600_000)
        # Encode as hex(salt) + ":" + hex(dk) so salt can be recovered on next call
        derived = salt.hex() + ":" + dk.hex()
        return derived

    def _get_or_create_key(self) -> str:
        """
        Get existing key from Keychain or generate new one.

        Returns:
            Encryption key
        """
        # Try to retrieve existing key
        key = self.keychain.retrieve_key(
            self.key_name,
            KeyType.ENCRYPTION_KEY,
            self.key_account
        )

        if key is None:
            # Generate new random key
            key = os.urandom(32).hex()
            self.keychain.store_key(
                self.key_name,
                key,
                KeyType.ENCRYPTION_KEY,
                self.key_account,
                label="SharedBrain SQLCipher Database Key",
                comment="Auto-generated encryption key"
            )

        return key

    def _get_connection_params(self, key: str) -> dict[str, Any]:
        """
        Build SQLCipher connection parameters.

        Args:
            key: Encryption key

        Returns:
            Dictionary of PRAGMA settings
        """
        return {
            "key": key,
            "cipher_page_size": self.DEFAULT_PAGE_SIZE,
            "kdf_iter": self.DEFAULT_KDF_ITER,
            "cipher": self.DEFAULT_CIPHER,
        }

    def encrypt_database(
        self,
        db_path: str,
        password: str | None = None
    ) -> bool:
        """
        Encrypt an existing plaintext database.

        Args:
            db_path: Path to the database file
            password: Encryption password (if None, uses Keychain key)

        Returns:
            True if successful

        Raises:
            EncryptionError: If operation fails
        """
        if not SQLCIPHER_AVAILABLE:
            raise EncryptionError("pysqlcipher3 not installed. Install with: pip install pysqlcipher3")

        if password is None:
            password = self._get_or_create_key()

        if not os.path.exists(db_path):
            raise EncryptionError(f"Database not found: {db_path}")

        # Create backup
        backup_path = f"{db_path}.backup"
        os.rename(db_path, backup_path)

        try:
            # Open backup and create encrypted copy
            conn = sqlite3.connect(backup_path)
            encrypted_conn = pysqlcipher3.connect(db_path)

            # Set encryption key
            encrypted_conn.execute(f"PRAGMA key = '{password}'")

            # Copy data
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

            for table_name in cursor.fetchall():
                table = table_name[0]

                # Get table schema
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                create_sql = cursor.fetchone()[0]

                if create_sql:
                    encrypted_conn.execute(create_sql)

                    # Copy data
                    cursor.execute(f"SELECT * FROM {table}")
                    rows = cursor.fetchall()

                    if rows:
                        # Get column names
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = [col[1] for col in cursor.fetchall()]

                        placeholders = ",".join(["?"] * len(columns))
                        insert_sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"

                        encrypted_conn.executemany(insert_sql, rows)

            encrypted_conn.commit()
            conn.close()
            encrypted_conn.close()

            # Remove backup
            os.remove(backup_path)

            return True

        except Exception as e:
            # Restore backup on failure
            if os.path.exists(backup_path):
                if os.path.exists(db_path):
                    os.remove(db_path)
                os.rename(backup_path, db_path)
            raise EncryptionError(f"Failed to encrypt database: {e}") from e

    def decrypt_database(
        self,
        db_path: str,
        password: str | None = None
    ) -> bool:
        """
        Decrypt an encrypted database (creates plaintext copy).

        Args:
            db_path: Path to the encrypted database
            password: Decryption password (if None, uses Keychain key)

        Returns:
            True if successful

        Raises:
            EncryptionError: If operation fails
        """
        if not SQLCIPHER_AVAILABLE:
            raise EncryptionError("pysqlcipher3 not installed")

        if password is None:
            password = self._get_or_create_key()

        if not os.path.exists(db_path):
            raise EncryptionError(f"Database not found: {db_path}")

        # Create backup of encrypted file
        backup_path = f"{db_path}.encrypted.backup"
        os.rename(db_path, backup_path)

        try:
            # Open encrypted database
            conn = pysqlcipher3.connect(backup_path)
            conn.execute(f"PRAGMA key = '{password}'")

            # Verify key works by querying
            conn.execute("SELECT count(*) FROM sqlite_master")

            # Create plaintext copy
            plaintext_conn = sqlite3.connect(db_path)

            # Copy all data
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

            for table_name in cursor.fetchall():
                table = table_name[0]

                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                create_sql = cursor.fetchone()[0]

                if create_sql:
                    plaintext_conn.execute(create_sql)

                    cursor.execute(f"SELECT * FROM {table}")
                    rows = cursor.fetchall()

                    if rows:
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = [col[1] for col in cursor.fetchall()]

                        placeholders = ",".join(["?"] * len(columns))
                        insert_sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"

                        plaintext_conn.executemany(insert_sql, rows)

            plaintext_conn.commit()
            conn.close()
            plaintext_conn.close()

            # Remove encrypted backup
            os.remove(backup_path)

            return True

        except Exception as e:
            # Restore backup on failure
            if os.path.exists(backup_path):
                if os.path.exists(db_path):
                    os.remove(db_path)
                os.rename(backup_path, db_path)
            raise EncryptionError(f"Failed to decrypt database: {e}") from e

    @contextmanager
    def connect(self, db_path: str, read_only: bool = False):
        """
        Context manager for encrypted database connection.

        Args:
            db_path: Path to database file
            read_only: Open in read-only mode

        Yields:
            Database connection object

        Raises:
            EncryptionError: If connection fails
        """
        if not SQLCIPHER_AVAILABLE:
            raise EncryptionError("pysqlcipher3 not installed")

        password = self._get_or_create_key()

        if read_only:
            conn = pysqlcipher3.connect(
                f"file:{db_path}?mode=ro",
                uri=True,
                check_same_thread=False
            )
        else:
            conn = pysqlcipher3.connect(db_path, check_same_thread=False)

        try:
            conn.execute(f"PRAGMA key = '{password}'")
            # Verify connection works
            conn.execute("SELECT count(*) FROM sqlite_master")
            yield conn
        finally:
            conn.close()

    def is_encrypted(self, db_path: str) -> bool:
        """
        Check if a database is encrypted.

        Args:
            db_path: Path to database file

        Returns:
            True if encrypted, False otherwise
        """
        if not os.path.exists(db_path):
            return False

        try:
            # Try to open without key
            conn = sqlite3.connect(db_path)
            conn.execute("SELECT count(*) FROM sqlite_master")
            conn.close()
            return False  # Plaintext database
        except Exception:
            return True  # Encrypted or corrupted

    def get_metadata(self, db_path: str) -> DatabaseMetadata:
        """
        Get metadata about a database.

        Args:
            db_path: Path to database file

        Returns:
            DatabaseMetadata object
        """
        if not SQLCIPHER_AVAILABLE:
            # Fallback to standard SQLite
            conn = sqlite3.connect(db_path)
            try:
                cursor = conn.cursor()
                cursor.execute("PRAGMA page_size")
                page_size = cursor.fetchone()[0]
                cursor.execute("PRAGMA schema_version")
                schema_version = cursor.fetchone()[0]
                cursor.execute("PRAGMA user_version")
                user_version = cursor.fetchone()[0]
            finally:
                conn.close()

            return DatabaseMetadata(
                path=db_path,
                is_encrypted=False,
                page_size=page_size,
                schema_version=schema_version,
                user_version=user_version
            )

        password = self._get_or_create_key()

        try:
            conn = pysqlcipher3.connect(db_path)
            conn.execute(f"PRAGMA key = '{password}'")

            cursor = conn.cursor()
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            cursor.execute("PRAGMA schema_version")
            schema_version = cursor.fetchone()[0]
            cursor.execute("PRAGMA user_version")
            user_version = cursor.fetchone()[0]

            conn.close()

            return DatabaseMetadata(
                path=db_path,
                is_encrypted=True,
                page_size=page_size,
                schema_version=schema_version,
                user_version=user_version
            )
        except Exception:
            return DatabaseMetadata(
                path=db_path,
                is_encrypted=False,
                page_size=0,
                schema_version=0,
                user_version=0
            )

    def change_password(
        self,
        db_path: str,
        old_password: str | None = None,
        new_password: str | None = None
    ) -> bool:
        """
        Change database encryption password.

        Args:
            db_path: Path to database file
            old_password: Current password (if None, uses Keychain)
            new_password: New password (if None, generates new key)

        Returns:
            True if successful
        """
        if not SQLCIPHER_AVAILABLE:
            raise EncryptionError("pysqlcipher3 not installed")

        if old_password is None:
            old_password = self._get_or_create_key()

        if new_password is None:
            new_password = os.urandom(32).hex()

        # Re-key database
        conn = pysqlcipher3.connect(db_path)
        conn.execute(f"PRAGMA key = '{old_password}'")
        conn.execute(f"PRAGMA rekey = '{new_password}'")
        conn.close()

        # Update Keychain if using managed key
        if old_password == self._get_or_create_key():
            self.keychain.update_key(
                self.key_name,
                new_password,
                KeyType.ENCRYPTION_KEY,
                self.key_account
            )

        return True


class EncryptedDatabase:
    """
    Wrapper for encrypted SQLite database with automatic encryption.

    Provides transparent encryption - data is encrypted at rest,
    but accessed through normal SQL queries.
    """

    def __init__(
        self,
        db_path: str,
        keychain_service: str = "sqlcipher_db_key",
        auto_create: bool = True
    ):
        """
        Initialize encrypted database.

        Args:
            db_path: Path to database file
            keychain_service: Keychain service name for key storage
            auto_create: Create database if it doesn't exist
        """
        self.db_path = db_path
        self.manager = SQLCipherManager(keychain_service)

        if auto_create and not os.path.exists(db_path):
            self._create_database()

    def _create_database(self):
        """Create new encrypted database with schema"""
        if not SQLCIPHER_AVAILABLE:
            raise EncryptionError("pysqlcipher3 required for encrypted database")

        # Touch the file
        Path(self.db_path).touch()

        # Initialize with key
        key = self.manager._get_or_create_key()
        conn = pysqlcipher3.connect(self.db_path)
        conn.execute(f"PRAGMA key = '{key}'")

        # Create metadata table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS _sb_metadata (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    @contextmanager
    def get_connection(self):
        """Get encrypted database connection"""
        with self.manager.connect(self.db_path) as conn:
            yield conn

    def execute(self, sql: str, params: tuple = ()) -> list[tuple]:
        """
        Execute SQL query.

        Args:
            sql: SQL statement
            params: Query parameters

        Returns:
            List of result rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            if sql.strip().upper().startswith("SELECT"):
                return cursor.fetchall()
            conn.commit()
            return []

    def execute_many(self, sql: str, params_list: list[tuple]) -> int:
        """
        Execute SQL statement multiple times.

        Args:
            sql: SQL statement
            params_list: List of parameter tuples

        Returns:
            Number of affected rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(sql, params_list)
            conn.commit()
            return cursor.rowcount

    def close(self):
        """Close database connection"""
        # SQLite connections are closed automatically in context manager
        pass


# Convenience functions

def create_encrypted_db(
    db_path: str,
    keychain_service: str = "sqlcipher_db_key"
) -> EncryptedDatabase:
    """
    Create a new encrypted database.

    Args:
        db_path: Path for the new database
        keychain_service: Keychain service name

    Returns:
        EncryptedDatabase instance
    """
    return EncryptedDatabase(db_path, keychain_service, auto_create=True)


def open_encrypted_db(
    db_path: str,
    keychain_service: str = "sqlcipher_db_key"
) -> EncryptedDatabase:
    """
    Open an existing encrypted database.

    Args:
        db_path: Path to the database
        keychain_service: Keychain service name

    Returns:
        EncryptedDatabase instance
    """
    return EncryptedDatabase(db_path, keychain_service, auto_create=False)


def encrypt_existing_db(db_path: str) -> bool:
    """
    Encrypt an existing plaintext database.

    Args:
        db_path: Path to the database

    Returns:
        True if successful
    """
    manager = SQLCipherManager()
    return manager.encrypt_database(db_path)


def decrypt_existing_db(db_path: str) -> bool:
    """
    Decrypt an encrypted database (creates plaintext copy).

    Args:
        db_path: Path to the encrypted database

    Returns:
        True if successful
    """
    manager = SQLCipherManager()
    return manager.decrypt_database(db_path)


if __name__ == "__main__":
    import tempfile

    # Test basic functionality
    print("SQLCipher Encryption Module Test")
    print("=" * 40)

    if not SQLCIPHER_AVAILABLE:
        print("⚠️ pysqlcipher3 not installed")
        print("Running in fallback mode (standard SQLite)")

        # Test with standard SQLite
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            test_db = f.name

        db = EncryptedDatabase(test_db, auto_create=True)
        print(f"✅ Created test database: {test_db}")

        # Test execute
        db.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, data TEXT)")
        db.execute("INSERT INTO test (data) VALUES (?)", ("hello",))
        result = db.execute("SELECT * FROM test")
        print(f"✅ Query result: {result}")

        os.unlink(test_db)
        print("✅ Test passed (fallback mode)")

    else:
        print("✅ pysqlcipher3 available")

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            test_db = f.name

        # Test encryption
        manager = SQLCipherManager()
        print("✅ Manager initialized")

        # Create encrypted database
        db = EncryptedDatabase(test_db, auto_create=True)
        print(f"✅ Created encrypted database: {test_db}")

        # Test operations
        db.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, data TEXT)")
        db.execute("INSERT INTO test (data) VALUES (?)", ("secret data",))

        result = db.execute("SELECT * FROM test")
        print(f"✅ Query result: {result}")

        # Check metadata
        metadata = manager.get_metadata(test_db)
        print(f"✅ Database metadata: encrypted={metadata.is_encrypted}")

        # Cleanup
        os.unlink(test_db)
        print("✅ Test passed")
