#!/usr/bin/env python3
"""
macOS Keychain Integration Module

Provides secure key storage and retrieval using macOS Keychain Services.
This module wraps the `security` command-line tool for Keychain operations.

Author: @Worker-Kiro
Task: M5-1 (Phase 1 Week 1)
Date: 2026-02-13
"""

import subprocess
from dataclasses import dataclass
from enum import Enum
from typing import Any


class KeychainError(Exception):
    """Base exception for Keychain operations"""
    pass


class KeyType(Enum):
    """Types of keys that can be stored"""
    API_KEY = "api_key"
    ENCRYPTION_KEY = "encryption_key"
    TOKEN = "token"
    PASSWORD = "password"


@dataclass
class KeychainItem:
    """Represents a Keychain item"""
    service: str
    account: str
    key_type: KeyType
    label: str | None = None
    comment: str | None = None


class KeychainManager:
    """
    Manages secure key storage using macOS Keychain.

    Uses the `security` command-line tool to interact with Keychain Services.
    All keys are stored in the user's default keychain with appropriate access controls.
    """

    def __init__(self, service_prefix: str = "com.sharedbrain"):
        """
        Initialize Keychain Manager.

        Args:
            service_prefix: Prefix for all service names (default: com.sharedbrain)
        """
        self.service_prefix = service_prefix

    def _get_service_name(self, key_name: str, key_type: KeyType) -> str:
        """Generate full service name"""
        return f"{self.service_prefix}.{key_type.value}.{key_name}"

    def store_key(
        self,
        key_name: str,
        key_value: str,
        key_type: KeyType = KeyType.API_KEY,
        account: str = "default",
        label: str | None = None,
        comment: str | None = None,
        update_if_exists: bool = True
    ) -> bool:
        """
        Store a key in macOS Keychain.

        Args:
            key_name: Unique identifier for the key
            key_value: The secret value to store
            key_type: Type of key (API_KEY, ENCRYPTION_KEY, TOKEN, PASSWORD)
            account: Account name (default: "default")
            label: Human-readable label
            comment: Additional comment
            update_if_exists: If True, update existing key; if False, raise error

        Returns:
            True if successful

        Raises:
            KeychainError: If operation fails
        """
        service = self._get_service_name(key_name, key_type)

        # Check if key already exists
        if self.key_exists(key_name, key_type, account):
            if update_if_exists:
                return self.update_key(key_name, key_value, key_type, account)
            else:
                raise KeychainError(f"Key already exists: {service}")

        # Build command
        cmd = [
            "security",
            "add-generic-password",
            "-s", service,
            "-a", account,
            "-w", key_value,
        ]

        if label:
            cmd.extend(["-l", label])

        if comment:
            cmd.extend(["-j", comment])

        # Add to keychain
        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            raise KeychainError(f"Failed to store key: {e.stderr}") from e

    def retrieve_key(
        self,
        key_name: str,
        key_type: KeyType = KeyType.API_KEY,
        account: str = "default"
    ) -> str | None:
        """
        Retrieve a key from macOS Keychain.

        Args:
            key_name: Unique identifier for the key
            key_type: Type of key
            account: Account name

        Returns:
            The key value, or None if not found

        Raises:
            KeychainError: If operation fails (other than not found)
        """
        service = self._get_service_name(key_name, key_type)

        cmd = [
            "security",
            "find-generic-password",
            "-s", service,
            "-a", account,
            "-w"  # Output password only
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            if "could not be found" in e.stderr:
                return None
            raise KeychainError(f"Failed to retrieve key: {e.stderr}") from e

    def update_key(
        self,
        key_name: str,
        new_value: str,
        key_type: KeyType = KeyType.API_KEY,
        account: str = "default"
    ) -> bool:
        """
        Update an existing key in Keychain.

        Args:
            key_name: Unique identifier for the key
            new_value: New secret value
            key_type: Type of key
            account: Account name

        Returns:
            True if successful

        Raises:
            KeychainError: If key doesn't exist or operation fails
        """
        service = self._get_service_name(key_name, key_type)

        # Verify key exists
        if not self.key_exists(key_name, key_type, account):
            raise KeychainError(f"Key not found: {service}")

        # Delete old key
        self.delete_key(key_name, key_type, account)

        # Store new key
        return self.store_key(key_name, new_value, key_type, account, update_if_exists=False)

    def delete_key(
        self,
        key_name: str,
        key_type: KeyType = KeyType.API_KEY,
        account: str = "default"
    ) -> bool:
        """
        Delete a key from Keychain.

        Args:
            key_name: Unique identifier for the key
            key_type: Type of key
            account: Account name

        Returns:
            True if successful

        Raises:
            KeychainError: If operation fails
        """
        service = self._get_service_name(key_name, key_type)

        cmd = [
            "security",
            "delete-generic-password",
            "-s", service,
            "-a", account
        ]

        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            if "could not be found" in e.stderr:
                return True  # Already deleted
            raise KeychainError(f"Failed to delete key: {e.stderr}") from e

    def key_exists(
        self,
        key_name: str,
        key_type: KeyType = KeyType.API_KEY,
        account: str = "default"
    ) -> bool:
        """
        Check if a key exists in Keychain.

        Args:
            key_name: Unique identifier for the key
            key_type: Type of key
            account: Account name

        Returns:
            True if key exists, False otherwise
        """
        service = self._get_service_name(key_name, key_type)

        cmd = [
            "security",
            "find-generic-password",
            "-s", service,
            "-a", account
        ]

        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError:
            return False

    def list_keys(self, key_type: KeyType | None = None) -> list[dict[str, Any]]:
        """
        List all keys managed by this service.

        Args:
            key_type: Filter by key type (optional)

        Returns:
            List of key metadata dictionaries
        """
        # Build search pattern
        if key_type:
            pattern = f"{self.service_prefix}.{key_type.value}."
        else:
            pattern = f"{self.service_prefix}."

        # Dump all generic passwords
        cmd = ["security", "dump-keychain"]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # Parse output (simplified - real implementation would need proper parsing)
            keys = []
            lines = result.stdout.split('\n')
            current_item = {}

            for line in lines:
                line = line.strip()
                if line.startswith('keychain:'):
                    if current_item and 'service' in current_item:
                        if pattern in current_item.get('service', ''):
                            keys.append(current_item)
                    current_item = {}
                elif '"svce"' in line:
                    # Extract service name
                    parts = line.split('"')
                    if len(parts) >= 4:
                        current_item['service'] = parts[3]
                elif '"acct"' in line:
                    # Extract account name
                    parts = line.split('"')
                    if len(parts) >= 4:
                        current_item['account'] = parts[3]

            # Add last item
            if current_item and 'service' in current_item:
                if pattern in current_item.get('service', ''):
                    keys.append(current_item)

            return keys
        except subprocess.CalledProcessError as e:
            raise KeychainError(f"Failed to list keys: {e.stderr}") from e


# Convenience functions for common operations

def store_api_key(name: str, value: str, **kwargs) -> bool:
    """Store an API key"""
    manager = KeychainManager()
    return manager.store_key(name, value, KeyType.API_KEY, **kwargs)


def retrieve_api_key(name: str, **kwargs) -> str | None:
    """Retrieve an API key"""
    manager = KeychainManager()
    return manager.retrieve_key(name, KeyType.API_KEY, **kwargs)


def store_encryption_key(name: str, value: str, **kwargs) -> bool:
    """Store an encryption key"""
    manager = KeychainManager()
    return manager.store_key(name, value, KeyType.ENCRYPTION_KEY, **kwargs)


def retrieve_encryption_key(name: str, **kwargs) -> str | None:
    """Retrieve an encryption key"""
    manager = KeychainManager()
    return manager.retrieve_key(name, KeyType.ENCRYPTION_KEY, **kwargs)


if __name__ == "__main__":
    # Basic test
    manager = KeychainManager()

    # Test store and retrieve
    test_key = "test_key"
    test_value = "test_secret_value_123"

    print(f"Storing test key: {test_key}")
    manager.store_key(test_key, test_value, KeyType.API_KEY)

    print(f"Retrieving test key: {test_key}")
    retrieved = manager.retrieve_key(test_key, KeyType.API_KEY)

    if retrieved == test_value:
        print("✅ Test passed: Key stored and retrieved successfully")
    else:
        print(f"❌ Test failed: Expected '{test_value}', got '{retrieved}'")

    # Cleanup
    print(f"Deleting test key: {test_key}")
    manager.delete_key(test_key, KeyType.API_KEY)

    print("✅ Keychain integration test complete")
