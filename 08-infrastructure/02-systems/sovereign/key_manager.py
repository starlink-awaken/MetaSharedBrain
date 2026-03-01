import hashlib
import hmac
import os
from pathlib import Path

from zk_poa_v2 import ZKPoA


class SovereignKeyError(Exception):
    """Sovereign Key Manager 自定义异常基类"""
    pass


class SovereignKeyMissingError(SovereignKeyError):
    """密钥缺失异常"""
    pass


class SovereignKeyManager:
    """
    Sovereign Key Distribution System (RFC-011).
    Derives delegate keys for Digital Twins based on Master Secret and Hardware Fingerprint.

    安全修复 (SEC-001):
    - 移除硬编码默认密钥
    - 强制从环境变量 SHAREDBRAIN_SOVEREIGN_KEY 读取主密钥
    """

    # 最小密钥长度 (字节) - 256 bits
    MIN_KEY_LENGTH = 32

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.poa = ZKPoA(root_dir)
        self.master_secret = self._load_master_secret()
        self.fingerprint = self.poa.get_device_fingerprint()

    def _load_master_secret(self) -> str:
        """
        从环境变量加载主密钥

        Returns:
            主密钥字符串

        Raises:
            SovereignKeyMissingError: 当生产模式下环境变量未设置或密钥强度不足时
        """
        master_secret = os.environ.get("SHAREDBRAIN_SOVEREIGN_KEY")

        if master_secret is None:
            raise SovereignKeyMissingError(
                "SHAREDBRAIN_SOVEREIGN_KEY environment variable is not set. "
                "Generate a 32+ character random key and export it before starting SharedBrain."
            )

        if len(master_secret) < self.MIN_KEY_LENGTH:
            raise SovereignKeyMissingError(
                f"SHAREDBRAIN_SOVEREIGN_KEY must be at least {self.MIN_KEY_LENGTH} "
                f"characters (256 bits). Current length: {len(master_secret)}"
            )

        return master_secret

    def derive_twin_key(self, twin_id: str) -> str:
        """
        Derives a sub-key for a specific Digital Twin.
        Formula: HMAC_SHA256(Master_Secret, Fingerprint + Twin_ID)
        """
        salt = self.fingerprint.encode()
        message = twin_id.encode()

        # Double layer derivation for security
        base_key = hmac.new(self.master_secret.encode(), salt, hashlib.sha256).digest()
        twin_key = hmac.new(base_key, message, hashlib.sha256).hexdigest()

        return twin_key

    def sign_action(self, twin_key: str, action_data: str) -> str:
        """Signs an action with the twin's delegate key."""
        return hmac.new(twin_key.encode(), action_data.encode(), hashlib.sha256).hexdigest()

    def sign_fragment(self, fragment_content: str) -> str:
        """
        Signs a GENE fragment using the Hardware Fingerprint and Master Secret.
        Formula: HMAC_SHA256(Master_Secret, Fingerprint + Fragment_Content)
        """
        salt = self.fingerprint.encode()
        message = fragment_content.encode()

        # Bind to hardware context
        base_key = hmac.new(self.master_secret.encode(), salt, hashlib.sha256).digest()
        signature = hmac.new(base_key, message, hashlib.sha256).hexdigest()

        return signature

    def verify_fragment(self, fragment_content: str, signature: str) -> bool:
        """Verifies if a GENE fragment's signature matches the current hardware context."""
        expected_sig = self.sign_fragment(fragment_content)
        return hmac.compare_digest(signature, expected_sig)

    def verify_action(self, twin_id: str, action_data: str, signature: str) -> bool:
        """Verifies if an action was signed by the legitimate delegate key."""
        expected_key = self.derive_twin_key(twin_id)
        expected_sig = self.sign_action(expected_key, action_data)
        return hmac.compare_digest(signature, expected_sig)

if __name__ == "__main__":
    km = SovereignKeyManager(Path(os.getcwd()))
    t_id = "@DigitalTwin-01"
    key = km.derive_twin_key(t_id)
    print(f"Twin ID: {t_id}")
    print(f"Derived Key: {key[:16]}... (Truncated)")

    action = "EXECUTE_PURCHASE_CONTRACT_001"
    sig = km.sign_action(key, action)
    print(f"Action: {action}")
    print(f"Signature: {sig}")
    print(f"Verification: {km.verify_action(t_id, action, sig)}")
