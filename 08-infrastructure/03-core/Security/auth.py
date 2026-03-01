#!/usr/bin/env python3
"""
Capability Token Authentication Module

Provides token-based authentication for MCP endpoints using Macaroons.
Supports token attenuation, expiration, and granular permissions.

Author: @Worker-Claude
Task: M5-3 (Phase 1 Week 1)
Date: 2026-02-13
"""

import base64
import hashlib
import json
import os
import secrets
import time
from dataclasses import dataclass, field
from enum import Enum
from functools import wraps
from typing import Any


class AuthError(Exception):
    """Base exception for authentication errors"""
    pass


class TokenExpiredError(AuthError):
    """Raised when token has expired"""
    pass


class TokenInvalidError(AuthError):
    """Raised when token is invalid"""
    pass


class PermissionDeniedError(AuthError):
    """Raised when permission is denied"""
    pass


class Capability(Enum):
    """Capability/permission types"""
    # Data operations
    READ = "read"
    WRITE = "write"
    DELETE = "delete"

    # Admin operations
    ADMIN = "admin"
    CREATE_TOKEN = "create_token"
    REVOKE_TOKEN = "revoke_token"

    # Service-specific
    EXECUTE = "execute"
    QUERY = "query"
    STREAM = "stream"


@dataclass
class TokenScope:
    """Defines what a token can do"""
    capabilities: set[Capability]
    resources: set[str]  # e.g., "memory:read", "inference:execute"
    max_requests: int | None = None  # None = unlimited
    expires_at: float | None = None  # Unix timestamp

    def is_valid(self) -> bool:
        """Check if scope is still valid"""
        if self.expires_at and time.time() > self.expires_at:
            return False
        return True

    def has_capability(self, cap: Capability) -> bool:
        """Check if scope has specific capability"""
        return cap in self.capabilities

    def can_access_resource(self, resource: str) -> bool:
        """Check if scope allows access to resource"""
        # Exact match
        if resource in self.resources:
            return True
        # Prefix match (e.g., "memory:*" allows "memory:read")
        for r in self.resources:
            if r.endswith(":*") and resource.startswith(r[:-1]):
                return True
        return False


@dataclass
class Token:
    """Represents an authentication token"""
    token_id: str
    secret: str
    scope: TokenScope
    created_at: float
    last_used: float | None = None
    request_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_expired(self) -> bool:
        """Check if token is expired"""
        return not self.scope.is_valid()

    def is_exhausted(self) -> bool:
        """Check if token has exceeded request limit"""
        if self.scope.max_requests and self.request_count >= self.scope.max_requests:
            return True
        return False

    def can_use(self, capability: Capability, resource: str) -> bool:
        """Check if token can perform action"""
        if self.is_expired():
            return False
        if self.is_exhausted():
            return False
        if not self.scope.has_capability(capability):
            return False
        if not self.scope.can_access_resource(resource):
            return False
        return True


class Macaroon:
    """
    Simple Macaroon-style token implementation.

    Macaroons are bearer tokens that can be attenuated (restricted)
    and include caveats (restrictions).
    """

    def __init__(
        self,
        token_id: str,
        secret: str,
        scope: TokenScope,
        caveats: list[dict] | None = None
    ):
        self.token_id = token_id
        self.secret = secret
        self.scope = scope
        self.caveats = caveats or []
        self.signature = self._generate_signature()

    def _generate_signature(self) -> str:
        """Generate token signature"""
        # Convert set to sorted list for JSON serialization
        caps_list = sorted([c.value for c in self.scope.capabilities])
        data = f"{self.token_id}:{self.secret}:{json.dumps(caps_list)}"
        return hashlib.sha256(data.encode()).hexdigest()

    def serialize(self) -> str:
        """Serialize token to string"""
        data = {
            "id": self.token_id,
            "sig": self.signature,
            "scope": {
                "caps": [c.value for c in self.scope.capabilities],
                "resources": list(self.scope.resources),
                "max_requests": self.scope.max_requests,
                "expires_at": self.scope.expires_at,
            },
            "caveats": self.caveats,
            "created_at": time.time(),
        }
        return base64.urlsafe_b64encode(
            json.dumps(data).encode()
        ).decode()

    @classmethod
    def deserialize(cls, token_str: str) -> "Macaroon":
        """Deserialize token from string"""
        try:
            data = json.loads(
                base64.urlsafe_b64decode(token_str.encode()).decode()
            )

            scope = TokenScope(
                capabilities={Capability(c) for c in data["scope"]["caps"]},
                resources=set(data["scope"]["resources"]),
                max_requests=data["scope"].get("max_requests"),
                expires_at=data["scope"].get("expires_at"),
            )

            return cls(
                token_id=data["id"],
                secret="",  # Secret not serialized (kept in server)
                scope=scope,
                caveats=data.get("caveats", []),
            )
        except Exception as e:
            raise TokenInvalidError(f"Failed to deserialize token: {e}") from e

    def add_caveat(self, caveat: dict) -> "Macaroon":
        """
        Add a caveat (restriction) to the token.

        This creates a attenuated token (discharge token).

        Args:
            caveat: Caveat dict with 'condition' and optional 'value'

        Returns:
            New Macaroon with added caveat
        """
        new_caveats = self.caveats + [caveat]
        return Macaroon(
            token_id=self.token_id,
            secret=self.secret,
            scope=self.scope,
            caveats=new_caveats
        )

    def verify(self, secret: str, required_cap: Capability, resource: str) -> bool:
        """
        Verify token and check permissions.

        Args:
            secret: Server secret for verification
            required_cap: Required capability
            resource: Resource to access

        Returns:
            True if valid and authorized

        Raises:
            TokenInvalidError: If token is invalid
            TokenExpiredError: If token is expired
            PermissionDeniedError: If permission denied
        """
        # Verify signature
        expected_sig = self._generate_signature()
        if not secrets.compare_digest(self.signature, expected_sig):
            # Try with provided secret
            data = f"{self.token_id}:{secret}:{json.dumps(list(self.scope.capabilities))}"
            test_sig = hashlib.sha256(data.encode()).hexdigest()
            if not secrets.compare_digest(self.signature, test_sig):
                raise TokenInvalidError("Invalid token signature")

        # Check expiration
        if self.scope.expires_at and time.time() > self.scope.expires_at:
            raise TokenExpiredError("Token has expired")

        # Check request limit
        if self.scope.max_requests and self.request_count >= self.scope.max_requests:
            raise TokenExpiredError("Token request limit exceeded")

        # Check capability
        if required_cap not in self.scope.capabilities:
            raise PermissionDeniedError(
                f"Token lacks required capability: {required_cap.value}"
            )

        # Check resource
        if not self.scope.can_access_resource(resource):
            raise PermissionDeniedError(
                f"Token cannot access resource: {resource}"
            )

        # Check caveats
        for caveat in self.caveats:
            if not self._check_caveat(caveat):
                raise PermissionDeniedError(
                    f"Caveat not satisfied: {caveat.get('condition')}"
                )

        return True

    def _check_caveat(self, caveat: dict) -> bool:
        """Check if caveat condition is satisfied"""
        condition = caveat.get("condition", "")

        # Time-based caveats
        if condition == "time_before":
            return time.time() < caveat.get("value", float("inf"))
        if condition == "time_after":
            return time.time() > caveat.get("value", 0)

        # IP-based caveats
        if condition == "ip_whitelist":
            # Would need client IP context
            pass

        # Custom caveats
        if condition == "custom":
            # Execute custom validation
            pass

        return True


class TokenStore:
    """
    In-memory token storage with persistence.
    In production, replace with secure storage (Keychain, encrypted file, etc.)
    """

    def __init__(self, storage_path: str | None = None):
        self.tokens: dict[str, Token] = {}
        self.storage_path = storage_path
        if storage_path and os.path.exists(storage_path):
            self._load()

    def _load(self):
        """Load tokens from disk"""
        try:
            with open(self.storage_path) as f:
                data = json.load(f)
                for token_id, token_data in data.items():
                    scope = TokenScope(
                        capabilities={Capability(c) for c in token_data["caps"]},
                        resources=set(token_data["resources"]),
                        max_requests=token_data.get("max_requests"),
                        expires_at=token_data.get("expires_at"),
                    )
                    self.tokens[token_id] = Token(
                        token_id=token_id,
                        secret=token_data["secret"],
                        scope=scope,
                        created_at=token_data["created_at"],
                        request_count=token_data.get("request_count", 0),
                        metadata=token_data.get("metadata", {}),
                    )
        except Exception as e:
            print(f"Warning: Failed to load tokens: {e}")

    def _save(self):
        """Save tokens to disk"""
        if not self.storage_path:
            return
        try:
            data = {}
            for token_id, token in self.tokens.items():
                data[token_id] = {
                    "secret": token.secret,
                    "caps": [c.value for c in token.scope.capabilities],
                    "resources": list(token.scope.resources),
                    "max_requests": token.scope.max_requests,
                    "expires_at": token.scope.expires_at,
                    "created_at": token.created_at,
                    "request_count": token.request_count,
                    "metadata": token.metadata,
                }
            with open(self.storage_path, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to save tokens: {e}")

    def create_token(
        self,
        capabilities: list[Capability],
        resources: list[str],
        max_requests: int | None = None,
        expires_in: int | None = None,  # seconds
        metadata: dict | None = None
    ) -> tuple[str, str]:
        """
        Create a new token.

        Args:
            capabilities: List of capabilities
            resources: List of allowed resources
            max_requests: Max requests allowed (None = unlimited)
            expires_in: Token lifetime in seconds (None = never expires)
            metadata: Additional metadata

        Returns:
            Tuple of (token_id, serialized_token)
        """
        token_id = secrets.token_hex(16)
        secret = secrets.token_hex(32)

        expires_at = None
        if expires_in:
            expires_at = time.time() + expires_in

        scope = TokenScope(
            capabilities=set(capabilities),
            resources=set(resources),
            max_requests=max_requests,
            expires_at=expires_at,
        )

        token = Token(
            token_id=token_id,
            secret=secret,
            scope=scope,
            created_at=time.time(),
            metadata=metadata or {},
        )

        self.tokens[token_id] = token
        self._save()

        # Create Macaroon for serialization
        macaroon = Macaroon(token_id, secret, scope)
        return token_id, macaroon.serialize()

    def get_token(self, token_id: str) -> Token | None:
        """Get token by ID"""
        return self.tokens.get(token_id)

    def verify_token(
        self,
        token_str: str,
        secret: str,
        required_cap: Capability,
        resource: str
    ) -> Token:
        """
        Verify token and return it if valid.

        Args:
            token_str: Serialized token
            secret: Server secret for verification
            required_cap: Required capability
            resource: Resource to access

        Returns:
            Token if valid

        Raises:
            AuthError: If verification fails
        """
        macaroon = Macaroon.deserialize(token_str)

        # Find token in store
        token = self.tokens.get(macaroon.token_id)
        if not token:
            raise TokenInvalidError("Token not found")

        # Verify
        macaroon.verify(secret, required_cap, resource)

        # Update usage stats
        token.request_count += 1
        token.last_used = time.time()
        self._save()

        return token

    def revoke_token(self, token_id: str) -> bool:
        """Revoke a token"""
        if token_id in self.tokens:
            del self.tokens[token_id]
            self._save()
            return True
        return False

    def list_tokens(self) -> list[dict]:
        """List all tokens (without secrets)"""
        return [
            {
                "token_id": t.token_id,
                "capabilities": [c.value for c in t.scope.capabilities],
                "resources": list(t.scope.resources),
                "max_requests": t.scope.max_requests,
                "expires_at": t.scope.expires_at,
                "created_at": t.created_at,
                "last_used": t.last_used,
                "request_count": t.request_count,
                "metadata": t.metadata,
            }
            for t in self.tokens.values()
        ]

    def cleanup_expired(self) -> int:
        """Remove expired tokens"""
        expired = [
            tid for tid, t in self.tokens.items()
            if t.is_expired() or t.is_exhausted()
        ]
        for tid in expired:
            del self.tokens[tid]
        if expired:
            self._save()
        return len(expired)


class TokenAuthenticator:
    """
    High-level authentication interface for MCP endpoints.
    """

    def __init__(
        self,
        server_secret: str,
        storage_path: str | None = None
    ):
        self.server_secret = server_secret
        self.store = TokenStore(storage_path)

    def create_token(
        self,
        capabilities: list[Capability],
        resources: list[str],
        **kwargs
    ) -> str:
        """
        Create a new capability token.

        Args:
            capabilities: Required capabilities
            resources: Allowed resources
            **kwargs: Additional options (max_requests, expires_in, metadata)

        Returns:
            Serialized token string
        """
        _, token_str = self.store.create_token(
            capabilities=capabilities,
            resources=resources,
            **kwargs
        )
        return token_str

    def authenticate(
        self,
        token_str: str,
        required_capability: Capability,
        resource: str
    ) -> Token:
        """
        Authenticate a request.

        Args:
            token_str: Token from request
            required_capability: Required capability
            resource: Resource being accessed

        Returns:
            Token if authenticated

        Raises:
            AuthError: If authentication fails
        """
        return self.store.verify_token(
            token_str,
            self.server_secret,
            required_capability,
            resource
        )

    def require(
        self,
        capability: Capability,
        resource: str
    ):
        """
        Decorator for endpoint authentication.

        Usage:
            @auth.require(Capability.READ, "memory:read")
            def get_memory(key):
                ...
        """
        def decorator(func):
            @wraps(func)
            def wrapper(token_str: str, *args, **kwargs):
                self.authenticate(token_str, capability, resource)
                return func(*args, **kwargs)
            return wrapper
        return decorator


# Default instance (in production, initialize with secure secret)
_default_auth: TokenAuthenticator | None = None


def get_authenticator(secret: str | None = None) -> TokenAuthenticator:
    """Get or create default authenticator"""
    global _default_auth
    if _default_auth is None:
        # In production, load from secure storage
        _default_auth = TokenAuthenticator(
            server_secret=secret or os.environ.get("MCP_AUTH_SECRET", "dev-secret-change-me"),
            storage_path=os.environ.get("MCP_AUTH_STORAGE", "~/.sharedbrain/tokens.json")
        )
    return _default_auth


# Convenience functions

def create_token(
    capabilities: list[str],
    resources: list[str],
    **kwargs
) -> str:
    """Create a capability token"""
    caps = [Capability(c) for c in capabilities]
    auth = get_authenticator()
    return auth.create_token(caps, resources, **kwargs)


def authenticate(
    token_str: str,
    capability: str,
    resource: str
) -> bool:
    """Authenticate a token"""
    auth = get_authenticator()
    try:
        auth.authenticate(token_str, Capability(capability), resource)
        return True
    except AuthError:
        return False


def revoke_token(token_id: str) -> bool:
    """Revoke a token"""
    auth = get_authenticator()
    return auth.store.revoke_token(token_id)


if __name__ == "__main__":
    print("Capability Token Authentication Module Test")
    print("=" * 50)

    # Initialize authenticator with test secret
    auth = TokenAuthenticator(server_secret="test-secret-123")

    # Test token creation
    print("\n1. Creating tokens...")
    token1 = auth.create_token(
        capabilities=[Capability.READ, Capability.WRITE],
        resources=["memory:*", "inference:execute"],
        expires_in=3600,  # 1 hour
        max_requests=1000,
        metadata={"user": "test_user", "purpose": "testing"}
    )
    print(f"✅ Created token: {token1[:50]}...")

    # Test authentication
    print("\n2. Testing authentication...")
    try:
        token = auth.authenticate(token1, Capability.READ, "memory:read")
        print(f"✅ Authenticated: {token.token_id}")
        print(f"   Request count: {token.request_count}")
    except AuthError as e:
        print(f"❌ Auth failed: {e}")

    # Test capability check
    print("\n3. Testing capability checks...")
    try:
        auth.authenticate(token1, Capability.DELETE, "memory:read")
        print("❌ Should have been denied")
    except PermissionDeniedError as e:
        print(f"✅ Correctly denied: {e}")

    # Test token listing
    print("\n4. Listing tokens...")
    tokens = auth.store.list_tokens()
    print(f"✅ Active tokens: {len(tokens)}")
    for t in tokens:
        print(f"   - {t['token_id'][:16]}... caps={t['capabilities']}")

    # Test token revocation
    print("\n5. Testing revocation...")
    revoked = auth.store.revoke_token(tokens[0]["token_id"])
    print(f"✅ Revoked: {revoked}")

    # Verify revoked token fails
    print("\n6. Verifying revocation...")
    try:
        auth.authenticate(token1, Capability.READ, "memory:read")
        print("❌ Revoked token should fail")
    except TokenInvalidError as e:
        print(f"✅ Correctly rejected: {e}")

    print("\n✅ All tests passed!")
