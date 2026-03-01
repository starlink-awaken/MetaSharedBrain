import os
import sys
import tempfile
import warnings
from pathlib import Path

# Add the hive system to path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "hive"))

from zk_poa import ZKPoA

# ════════════════════════════════════════════════════════════════════════════
# Legacy HMAC tests (backward-compatibility; calls now emit DeprecationWarning)
# ════════════════════════════════════════════════════════════════════════════

def test_zk_poa_flow():
    """Legacy HMAC flow still works (deprecated but not removed)."""
    secret_key = "super_secret_dev_key"
    nonce = "random_nonce_12345"

    with tempfile.TemporaryDirectory() as temp_dir:
        with open(os.path.join(temp_dir, "rule1.txt"), "w") as f:
            f.write("Rule 1")

        dir_hash = ZKPoA.hash_directory(temp_dir)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)

            proof = ZKPoA.generate_proof(nonce, dir_hash, secret_key)

            assert ZKPoA.verify_proof(proof, nonce, dir_hash, secret_key) is True
            assert ZKPoA.verify_proof(proof, "wrong_nonce", dir_hash, secret_key) is False
            assert ZKPoA.verify_proof(proof, nonce, "wrong_hash", secret_key) is False
            assert ZKPoA.verify_proof(proof, nonce, dir_hash, "wrong_key") is False


def test_legacy_methods_emit_deprecation_warning():
    """generate_proof and verify_proof must emit DeprecationWarning."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ZKPoA.generate_proof("n", "h", "k")
        assert any(issubclass(x.category, DeprecationWarning) for x in w)


# ════════════════════════════════════════════════════════════════════════════
# Schnorr ZK proof tests (new, RFC-3526 Group-14)
# ════════════════════════════════════════════════════════════════════════════

SECRET = "schnorr_test_secret_key_32chars!!"
NONCE  = "test_nonce_abc123"
CTX    = "sha256_of_some_governance_files"


def test_schnorr_proof_valid():
    """generate_zk_proof + verify_zk_proof round-trip should pass."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    assert ZKPoA.verify_zk_proof(proof) is True


def test_schnorr_proof_contains_expected_fields():
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    for field in ("R", "s", "e", "Y", "nonce", "context", "scheme"):
        assert field in proof


def test_schnorr_proof_scheme_label():
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    assert "schnorr" in proof["scheme"]
    assert "rfc3526" in proof["scheme"]


def test_schnorr_wrong_nonce_rejected():
    """Tampered nonce → verify must return False."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    tampered = dict(proof, nonce="wrong_nonce")
    assert ZKPoA.verify_zk_proof(tampered) is False


def test_schnorr_wrong_context_rejected():
    """Tampered context → verify must return False."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    tampered = dict(proof, context="tampered_hash")
    assert ZKPoA.verify_zk_proof(tampered) is False


def test_schnorr_tampered_R_rejected():
    """Flipping a bit in R breaks the proof."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    bad_R = format(int(proof["R"], 16) ^ 1, "x")
    tampered = dict(proof, R=bad_R)
    assert ZKPoA.verify_zk_proof(tampered) is False


def test_schnorr_tampered_s_rejected():
    """Flipping a bit in s breaks the proof."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    bad_s = format(int(proof["s"], 16) ^ 1, "x")
    tampered = dict(proof, s=bad_s)
    assert ZKPoA.verify_zk_proof(tampered) is False


def test_schnorr_expected_nonce_check():
    """verify_zk_proof with expected_nonce=correct passes."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    assert ZKPoA.verify_zk_proof(proof, expected_nonce=NONCE) is True


def test_schnorr_wrong_expected_nonce_rejected():
    """verify_zk_proof with expected_nonce=wrong rejected before group check."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    assert ZKPoA.verify_zk_proof(proof, expected_nonce="wrong") is False


def test_schnorr_different_secrets_produce_different_Y():
    """Two different secrets must produce different public commitments."""
    p1 = ZKPoA.generate_zk_proof(NONCE, CTX, "secret_one_padding_1111")
    p2 = ZKPoA.generate_zk_proof(NONCE, CTX, "secret_two_padding_2222")
    assert p1["Y"] != p2["Y"]


def test_schnorr_proof_not_reusable_for_different_context():
    """A proof generated for one context is invalid for another context."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    different_ctx = dict(proof, context="different_governance_hash")
    assert ZKPoA.verify_zk_proof(different_ctx) is False


def test_schnorr_malformed_proof_does_not_crash():
    """Missing fields or garbage values must return False, not raise."""
    assert ZKPoA.verify_zk_proof({}) is False
    assert ZKPoA.verify_zk_proof({"R": "gg", "s": "zz", "e": "00",
                                   "Y": "00", "nonce": "n", "context": "c"}) is False


def test_public_commitment_deterministic():
    """Same secret always produces the same Y."""
    Y1 = ZKPoA.public_commitment(SECRET)
    Y2 = ZKPoA.public_commitment(SECRET)
    assert Y1 == Y2


def test_public_commitment_in_proof():
    """Y in proof matches public_commitment() for same secret."""
    proof = ZKPoA.generate_zk_proof(NONCE, CTX, SECRET)
    expected_Y = ZKPoA.public_commitment(SECRET)
    assert int(proof["Y"], 16) == expected_Y


def test_hash_directory_empty(tmp_path):
    """hash_directory on nonexistent path returns zero-hash (not a crash)."""
    result = ZKPoA.hash_directory(str(tmp_path / "no_such_dir"))
    assert isinstance(result, str) and len(result) == 64


def test_hash_directory_stable(tmp_path):
    """Same directory contents → same hash on two calls."""
    (tmp_path / "file.txt").write_text("hello")
    h1 = ZKPoA.hash_directory(str(tmp_path))
    h2 = ZKPoA.hash_directory(str(tmp_path))
    assert h1 == h2

