"""
ZK-PoA v2 单元测试套件
测试覆盖 SEC-001 安全修复的所有方面

测试覆盖:
1. 密钥验证 (无硬编码密钥，密钥强度检查)
2. ECDSA 签名生成和验证
3. 证明过期机制 (5 分钟)
4. 挑战 - 响应机制
5. 边界条件和错误处理
"""

import base64
import os
import sys
import time
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import hashes

# 添加父目录到路径以便导入
sys.path.insert(0, str(Path(__file__).parent))

from cryptography.hazmat.primitives.asymmetric import ec
from zk_poa_v2 import (
    SecureZKPoA,
    ZKPoA,  # 向后兼容层
    ZKPoAError,
    ZKPoAKeyError,
)


class TestSecretSeedValidation(unittest.TestCase):
    """测试 SHAREDBRAIN_S4_SECRET 环境变量验证"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa")
        self.test_dir.mkdir(exist_ok=True)
        self.original_env = os.environ.get("SHAREDBRAIN_S4_SECRET")

    def tearDown(self):
        # 恢复原始环境变量
        if self.original_env:
            os.environ["SHAREDBRAIN_S4_SECRET"] = self.original_env
        elif "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_missing_secret_raises_error(self):
        """测试缺失密钥时抛出异常"""
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

        with self.assertRaises(ZKPoAKeyError) as context:
            SecureZKPoA(self.test_dir)

        self.assertIn("SHAREDBRAIN_S4_SECRET", str(context.exception))
        self.assertIn("required", str(context.exception).lower())

    def test_weak_secret_raises_error(self):
        """测试弱密钥被拒绝"""
        os.environ["SHAREDBRAIN_S4_SECRET"] = "short"  # 仅 5 个字符

        with self.assertRaises(ZKPoAKeyError) as context:
            SecureZKPoA(self.test_dir)

        self.assertIn("256 bits", str(context.exception))
        self.assertIn("at least", str(context.exception).lower())

    def test_valid_secret_accepted(self):
        """测试有效密钥被接受"""
        os.environ["SHAREDBRAIN_S4_SECRET"] = "a" * 32  # 32 字符有效密钥

        try:
            poa = SecureZKPoA(self.test_dir)
            self.assertIsNotNone(poa)
        except ZKPoAKeyError:
            self.fail("有效密钥不应抛出异常")

    def test_minimum_length_exactly_32(self):
        """测试恰好 32 字符的密钥被接受"""
        os.environ["SHAREDBRAIN_S4_SECRET"] = "a" * 32

        poa = SecureZKPoA(self.test_dir)
        self.assertIsNotNone(poa)

    def test_length_31_rejected(self):
        """测试 31 字符密钥被拒绝"""
        os.environ["SHAREDBRAIN_S4_SECRET"] = "a" * 31

        with self.assertRaises(ZKPoAKeyError):
            SecureZKPoA(self.test_dir)


class TestECDSASigning(unittest.TestCase):
    """测试 ECDSA P-256 签名机制"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_ecdsa")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_proof_generation(self):
        """测试证明生成"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        # 验证证明包含所有必要字段
        required_fields = [
            "message", "signature", "challenge", "fingerprint",
            "core_hash", "timestamp", "algorithm", "version"
        ]

        for field in required_fields:
            self.assertIn(field, proof, f"证明缺少字段：{field}")

        # 验证算法标识
        self.assertEqual(proof["algorithm"], "ECDSA-P256-SHA256")
        self.assertEqual(proof["version"], "2.0")

    def test_proof_verification(self):
        """测试证明验证"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        is_valid = poa.verify_proof(proof)
        self.assertTrue(is_valid, "有效证明应该验证通过")

    def test_invalid_signature_rejected(self):
        """测试无效签名被拒绝"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        # 篡改签名
        proof["signature"] = base64.b64encode(b"tampered_signature").decode()

        is_valid = poa.verify_proof(proof)
        self.assertFalse(is_valid, "篡改的签名应该被拒绝")

    def test_tampered_message_rejected(self):
        """测试篡改的消息被拒绝"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        # 篡改消息
        original_message = proof["message"]
        proof["message"] = original_message.replace(":", ";", 1)

        is_valid = poa.verify_proof(proof)
        self.assertFalse(is_valid, "篡改的消息应该被拒绝")


class TestProofExpiration(unittest.TestCase):
    """测试证明过期机制"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_expiry")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_fresh_proof_accepted(self):
        """测试新鲜证明被接受"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        is_valid = poa.verify_proof(proof)
        self.assertTrue(is_valid)

    def test_expired_proof_rejected(self):
        """测试过期证明被拒绝"""
        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        # 修改时间戳为 6 分钟前 (超过 5 分钟限制)
        old_timestamp = int(time.time()) - 400
        old_challenge = proof["challenge"]
        old_fingerprint = proof["fingerprint"]
        old_core_hash = proof["core_hash"]
        old_message = f"{old_challenge}:{old_fingerprint}:{old_core_hash}:{old_timestamp}"

        # 使用旧时间戳重新签名
        old_signature = poa.private_key.sign(
            old_message.encode(),
            ec.ECDSA(hashes.SHA256())
        )

        expired_proof = {
            "message": old_message,
            "signature": base64.b64encode(old_signature).decode(),
            "challenge": old_challenge,
            "fingerprint": old_fingerprint,
            "core_hash": old_core_hash,
            "timestamp": str(old_timestamp),
            "algorithm": "ECDSA-P256-SHA256",
            "version": "2.0"
        }

        is_valid = poa.verify_proof(expired_proof)
        self.assertFalse(is_valid, "过期证明应该被拒绝")

    def test_boundary_expiration_time(self):
        """测试边界过期时间 (恰好 5 分钟)"""
        from cryptography.hazmat.primitives import hashes

        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        # 修改时间戳为恰好 5 分钟前 (300 秒)
        boundary_timestamp = int(time.time()) - 300
        challenge = proof["challenge"]
        fingerprint = proof["fingerprint"]
        core_hash = proof["core_hash"]
        message = f"{challenge}:{fingerprint}:{core_hash}:{boundary_timestamp}"

        signature = poa.private_key.sign(
            message.encode(),
            ec.ECDSA(hashes.SHA256())
        )

        boundary_proof = {
            "message": message,
            "signature": base64.b64encode(signature).decode(),
            "challenge": challenge,
            "fingerprint": fingerprint,
            "core_hash": core_hash,
            "timestamp": str(boundary_timestamp),
            "algorithm": "ECDSA-P256-SHA256",
            "version": "2.0"
        }

        # 边界情况应该仍然有效 (使用 <= 检查)
        is_valid = poa.verify_proof(boundary_proof)
        self.assertTrue(is_valid, "恰好 5 分钟的证明应该仍然有效")

    def test_proof_expiry_constant(self):
        """测试过期常量设置为 300 秒"""
        poa = SecureZKPoA(self.test_dir)
        self.assertEqual(poa.PROOF_EXPIRY_SECONDS, 300)


class TestChallengeResponse(unittest.TestCase):
    """测试挑战 - 响应机制"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_challenge")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_custom_challenge(self):
        """测试自定义挑战"""
        poa = SecureZKPoA(self.test_dir)
        custom_challenge = "my_custom_challenge_12345"

        proof = poa.generate_proof(custom_challenge)

        self.assertEqual(proof["challenge"], custom_challenge)

    def test_auto_generated_challenge(self):
        """测试自动生成挑战"""
        poa = SecureZKPoA(self.test_dir)

        proof1 = poa.generate_proof()
        proof2 = poa.generate_proof()

        # 两次生成的挑战应该不同
        self.assertNotEqual(proof1["challenge"], proof2["challenge"])

    def test_challenge_verification(self):
        """测试挑战验证"""
        poa = SecureZKPoA(self.test_dir)
        challenge = "test_challenge_xyz"

        proof = poa.generate_proof(challenge)

        # 使用正确挑战验证
        is_valid = poa.verify_proof(proof, expected_challenge=challenge)
        self.assertTrue(is_valid)

    def test_wrong_challenge_rejected(self):
        """测试错误挑战被拒绝"""
        poa = SecureZKPoA(self.test_dir)
        correct_challenge = "correct_challenge"
        wrong_challenge = "wrong_challenge"

        proof = poa.generate_proof(correct_challenge)

        # 使用错误挑战验证
        is_valid = poa.verify_proof(proof, expected_challenge=wrong_challenge)
        self.assertFalse(is_valid, "错误挑战应该被拒绝")


class TestDeviceFingerprint(unittest.TestCase):
    """测试设备指纹生成"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_fingerprint")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_fingerprint_format(self):
        """测试指纹格式"""
        poa = SecureZKPoA(self.test_dir)
        fingerprint = poa.get_device_fingerprint()

        # SHA-256 输出应该是 64 个十六进制字符
        self.assertEqual(len(fingerprint), 64)
        self.assertTrue(all(c in '0123456789abcdef' for c in fingerprint))

    def test_fingerprint_stability(self):
        """测试指纹稳定性"""
        poa = SecureZKPoA(self.test_dir)

        fp1 = poa.get_device_fingerprint()
        fp2 = poa.get_device_fingerprint()

        self.assertEqual(fp1, fp2, "同一设备的指纹应该稳定")


class TestCoreHash(unittest.TestCase):
    """测试核心文件哈希计算"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_corehash")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_core_hash_format(self):
        """测试核心哈希格式"""
        poa = SecureZKPoA(self.test_dir)
        core_hash = poa.get_core_hash()

        # SHA-256 输出应该是 64 个十六进制字符
        self.assertEqual(len(core_hash), 64)

    def test_core_hash_changes_with_file(self):
        """测试核心哈希随文件变化"""
        # 创建一个核心文件
        core_file = self.test_dir / "SOUL.md"
        core_file.write_text("initial content")

        poa = SecureZKPoA(self.test_dir)
        hash1 = poa.get_core_hash()

        # 修改文件内容
        core_file.write_text("modified content")

        hash2 = poa.get_core_hash()

        self.assertNotEqual(hash1, hash2, "文件修改后哈希应该改变")


class TestKeyManagement(unittest.TestCase):
    """测试密钥管理功能"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_keys")
        self.test_dir.mkdir(exist_ok=True)
        self.key_dir = self.test_dir / "keys"
        self.key_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_key_generation(self):
        """测试密钥生成"""
        poa = SecureZKPoA(self.test_dir)

        self.assertIsNotNone(poa.private_key)
        self.assertIsNotNone(poa.public_key)

    def test_key_info(self):
        """测试密钥信息"""
        poa = SecureZKPoA(self.test_dir)
        key_info = poa.get_key_info()

        self.assertEqual(key_info["algorithm"], "ECDSA-P256")
        self.assertEqual(key_info["key_size"], 256)
        self.assertEqual(key_info["mode"], "signer")
        self.assertTrue(key_info["has_private_key"])

    def test_public_key_export(self):
        """测试公钥导出"""
        poa = SecureZKPoA(self.test_dir)
        public_key_path = self.key_dir / "public.pem"

        poa.export_public_key(str(public_key_path))

        self.assertTrue(public_key_path.exists())

        # 验证导出的密钥可以被加载
        with open(public_key_path, "rb") as f:
            content = f.read()
            self.assertIn(b"BEGIN PUBLIC KEY", content)


class TestVerifierMode(unittest.TestCase):
    """测试验证器模式"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_verifier")
        self.test_dir.mkdir(exist_ok=True)
        self.key_dir = self.test_dir / "keys"
        self.key_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_verifier_cannot_generate_proof(self):
        """测试验证器不能生成证明"""
        # 首先创建签名器并导出公钥
        signer = SecureZKPoA(self.test_dir)
        public_key_path = self.key_dir / "public.pem"
        signer.export_public_key(str(public_key_path))

        # 创建验证器
        verifier = SecureZKPoA(
            self.test_dir,
            public_key_path=str(public_key_path)
        )

        self.assertEqual(verifier.mode, "verifier")

        # 尝试生成证明应该失败
        with self.assertRaises(ZKPoAKeyError):
            verifier.generate_proof()

    def test_verifier_can_verify(self):
        """测试验证器可以验证"""
        # 创建签名器
        signer = SecureZKPoA(self.test_dir)
        proof = signer.generate_proof()

        # 导出公钥并创建验证器
        public_key_path = self.key_dir / "public.pem"
        signer.export_public_key(str(public_key_path))

        verifier = SecureZKPoA(
            self.test_dir,
            public_key_path=str(public_key_path)
        )

        is_valid = verifier.verify_proof(proof)
        self.assertTrue(is_valid, "验证器应该能验证有效证明")


class TestBackwardCompatibility(unittest.TestCase):
    """测试向后兼容性"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_compat")
        self.test_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_testing_purposes_32chars"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_legacy_zkpoa_class(self):
        """测试旧版 ZKPoA 类"""
        # 旧版类应该仍然工作
        poa = ZKPoA(self.test_dir)

        # 应该能够生成和验证证明
        proof = poa.generate_proof()
        is_valid = poa.verify_proof(proof)

        self.assertTrue(is_valid)


class TestExceptionTypes(unittest.TestCase):
    """测试异常类型"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_exceptions")
        self.test_dir.mkdir(exist_ok=True)

    def test_zkpoa_error_base(self):
        """测试基础异常类型"""
        with self.assertRaises(ZKPoAError):
            raise ZKPoAKeyError("test")

    def test_key_error_type(self):
        """测试密钥异常类型"""
        os.environ["SHAREDBRAIN_S4_SECRET"] = "short"

        with self.assertRaises(ZKPoAKeyError):
            SecureZKPoA(self.test_dir)


class TestIntegration(unittest.TestCase):
    """集成测试"""

    def setUp(self):
        self.test_dir = Path("/tmp/test_zkpoa_integration")
        self.test_dir.mkdir(exist_ok=True)
        self.key_dir = self.test_dir / "keys"
        self.key_dir.mkdir(exist_ok=True)
        os.environ["SHAREDBRAIN_S4_SECRET"] = "test_secret_key_for_integration_testing_32"

    def tearDown(self):
        if "SHAREDBRAIN_S4_SECRET" in os.environ:
            del os.environ["SHAREDBRAIN_S4_SECRET"]

    def test_full_workflow(self):
        """测试完整工作流程"""
        # 1. 创建签名器
        signer = SecureZKPoA(self.test_dir)

        # 2. 导出公钥
        public_key_path = self.key_dir / "public.pem"
        signer.export_public_key(str(public_key_path))

        # 3. 创建验证器
        verifier = SecureZKPoA(
            self.test_dir,
            public_key_path=str(public_key_path)
        )

        # 4. 生成挑战
        challenge = "integration_test_challenge"

        # 5. 签名器生成证明
        proof = signer.generate_proof(challenge)

        # 6. 验证器验证
        is_valid = verifier.verify_proof(proof, expected_challenge=challenge)
        self.assertTrue(is_valid)

    def test_multiple_proofs_same_key(self):
        """测试同一密钥的多个证明"""
        poa = SecureZKPoA(self.test_dir)

        proofs = []
        for i in range(5):
            proof = poa.generate_proof(f"challenge_{i}")
            proofs.append(proof)

        # 验证所有证明
        for i, proof in enumerate(proofs):
            is_valid = poa.verify_proof(proof, expected_challenge=f"challenge_{i}")
            self.assertTrue(is_valid, f"证明 {i} 应该有效")

    def test_concurrent_verification(self):
        """测试并发验证"""
        import threading

        poa = SecureZKPoA(self.test_dir)
        proof = poa.generate_proof()

        results = []

        def verify():
            result = poa.verify_proof(proof)
            results.append(result)

        # 创建多个验证线程
        threads = []
        for _ in range(10):
            t = threading.Thread(target=verify)
            threads.append(t)
            t.start()

        # 等待所有线程完成
        for t in threads:
            t.join()

        # 所有验证都应该成功
        self.assertEqual(len(results), 10)
        self.assertTrue(all(results))


if __name__ == "__main__":
    # 运行测试
    unittest.main(verbosity=2)
