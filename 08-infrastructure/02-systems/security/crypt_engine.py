import base64
import hashlib
import os

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class crypt_engine:
    def __init__(self, secret_key: str | None = None):
        self.key = secret_key or self._derive_key_from_env()
        self.fernet = Fernet(self.key)

    def _derive_key_from_env(self) -> bytes:
        password = os.environ.get("SHAREDBRAIN_SECRET", "default_emergency_secret").encode()
        salt = b"sharedbrain_salt_v1"
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password))

    def encrypt(self, data: str) -> str:
        return self.fernet.encrypt(data.encode()).decode()

    def decrypt(self, encrypted_data: str) -> str:
        return self.fernet.decrypt(encrypted_data.encode()).decode()

    def get_deterministic_id(self, data: str) -> str:
        return hashlib.sha256(data.encode()).hexdigest()[:16]


if __name__ == "__main__":
    engine = crypt_engine()
    original = "Critical Knowledge Pattern"
    encrypted = engine.encrypt(original)
    decrypted = engine.decrypt(encrypted)
    print(f"Original: {original}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    print(f"Deterministic ID: {engine.get_deterministic_id(original)}")
