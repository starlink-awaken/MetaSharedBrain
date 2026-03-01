"""
ZK-PoA - Zero-Knowledge Proof of Alignment
============================================
Schnorr protocol over MODP Group 14 (RFC 3526, 2048-bit safe prime).
Non-interactive via Fiat-Shamir transform.

Replaces HMAC-SHA256 (symmetric shared-secret authentication) with a proper
zero-knowledge proof of knowledge of the discrete log of the secret key.

Protocol (non-interactive Schnorr):
  Setup:
    - p = RFC-3526 Group-14 prime (2048-bit safe prime, q = (p-1)/2)
    - g = 2 (generator of the prime-order subgroup of order q)
    - x = int(H(secret_key)) mod q          (private witness)
    - Y = pow(g, x, p)                      (public commitment)
  Prove (Fiat-Shamir):
    1. r = random in [1, q-1]
    2. R = pow(g, r, p)
    3. e = int(H(R || Y || nonce || context)) mod q   (challenge)
    4. s = (r - e * x) mod q                          (response)
    proof = (R, s, e)
  Verify:
    check pow(g, s, p) * pow(Y, e, p) mod p == R

Zero-knowledge property: s reveals nothing about x because r is uniformly
random — the distribution of (R, s) is simulatable without x.

Backward compatibility:
  hash_directory() is preserved unchanged.
  The old HMAC-based generate_proof / verify_proof are kept as deprecated
  aliases; use generate_zk_proof / verify_zk_proof for the new scheme.
"""

import hashlib
import hmac
import os
import secrets
import warnings

# ---------------------------------------------------------------------------
# RFC 3526 Group 14 – 2048-bit MODP prime (p) and its generator (g = 2)
# q = (p - 1) // 2  (order of the prime subgroup; p is a safe prime)
# ---------------------------------------------------------------------------
_P_HEX = (
    "FFFFFFFF FFFFFFFF C90FDAA2 2168C234 C4C6628B 80DC1CD1"
    "29024E08 8A67CC74 020BBEA6 3B139B22 514A0879 8E3404DD"
    "EF9519B3 CD3A431B 302B0A6D F25F1437 4FE1356D 6D51C245"
    "E485B576 625E7EC6 F44C42E9 A637ED6B 0BFF5CB6 F406B7ED"
    "EE386BFB 5A899FA5 AE9F2411 7C4B1FE6 49286651 ECE45B3D"
    "C2007CB8 A163BF05 98DA4836 1C55D39A 69163FA8 FD24CF5F"
    "83655D23 DCA3AD96 1C62F356 208552BB 9ED52907 7096966D"
    "670C354E 4ABC9804 F1746C08 CA18217C 32905E46 2E36CE3B"
    "E39E772C 180E8603 9B2783A2 EC07A28F B5C55DF0 6F4C52C9"
    "DE2BCBF6 95581718 3995497C EA956AE5 15D22618 98FA0510"
    "15728E5A 8AACAA68 FFFFFFFF FFFFFFFF"
)
_P = int(_P_HEX.replace(" ", ""), 16)
_Q = (_P - 1) // 2   # safe prime: q is also prime
_G = 2               # generator
_QBYTES = (_Q.bit_length() + 7) // 8


def _h_int(*parts: bytes) -> int:
    """SHA-256 hash of concatenated parts → integer mod q."""
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return int.from_bytes(h.digest(), "big") % _Q


class ZKPoA:
    """
    Zero-Knowledge Proof of Alignment (ZK-PoA).

    Implements a non-interactive Schnorr proof over RFC-3526 Group 14.
    The prover demonstrates knowledge of ``secret_key`` (as discrete log
    of a public commitment) without revealing the key itself.
    """

    # ------------------------------------------------------------------
    # Directory hashing (unchanged from v1 for backward compat)
    # ------------------------------------------------------------------
    @staticmethod
    def hash_directory(path: str) -> str:
        """Calculate a stable SHA-256 hash of a directory's contents."""
        hasher = hashlib.sha256()
        if not os.path.exists(path):
            return hasher.hexdigest()
        for root, _, files in sorted(os.walk(path)):
            for file in sorted(files):
                filepath = os.path.join(root, file)
                with open(filepath, "rb") as f:
                    while chunk := f.read(8192):
                        hasher.update(chunk)
        return hasher.hexdigest()

    # ------------------------------------------------------------------
    # Schnorr ZK proof (new, non-interactive, Fiat-Shamir)
    # ------------------------------------------------------------------
    @staticmethod
    def _derive_witness(secret_key: str) -> int:
        """Derive private witness x = H(secret_key) mod q."""
        return _h_int(secret_key.encode())

    @staticmethod
    def public_commitment(secret_key: str) -> int:
        """Return the public commitment Y = g^x mod p for *secret_key*."""
        x = ZKPoA._derive_witness(secret_key)
        return pow(_G, x, _P)

    @staticmethod
    def generate_zk_proof(nonce: str, directory_hash: str, secret_key: str) -> dict:
        """Generate a non-interactive Schnorr ZK proof.

        Args:
            nonce:          Fresh nonce (replay protection).
            directory_hash: Context string (e.g. hash of watched files).
            secret_key:     The private secret (witness); never transmitted.

        Returns:
            dict with keys: R (hex), s (hex), e (hex), Y (hex), nonce, context.
            The proof is self-contained for verification.
        """
        x = ZKPoA._derive_witness(secret_key)
        Y = pow(_G, x, _P)

        # Step 1-2: random commitment
        r = secrets.randbelow(_Q - 1) + 1
        R = pow(_G, r, _P)

        # Step 3: Fiat-Shamir challenge
        ctx = f"{directory_hash}:{nonce}".encode()
        e = _h_int(R.to_bytes(_QBYTES, "big"), Y.to_bytes(_QBYTES, "big"), ctx)

        # Step 4: response
        s = (r - e * x) % _Q

        return {
            "R":       format(R, "x"),
            "s":       format(s, "x"),
            "e":       format(e, "x"),
            "Y":       format(Y, "x"),
            "nonce":   nonce,
            "context": directory_hash,
            "scheme":  "schnorr-fiat-shamir-rfc3526-g14",
        }

    @staticmethod
    def verify_zk_proof(proof: dict, expected_nonce: str | None = None) -> bool:
        """Verify a non-interactive Schnorr ZK proof.

        Verification is public — does not require the secret key.

        Args:
            proof:          Dict returned by generate_zk_proof.
            expected_nonce: If given, also checks nonce equality.

        Returns:
            True if the proof is valid, False otherwise.
        """
        try:
            R = int(proof["R"], 16)
            s = int(proof["s"], 16)
            e = int(proof["e"], 16)
            Y = int(proof["Y"], 16)
            nonce = proof["nonce"]
            ctx_str = proof["context"]

            if expected_nonce is not None and nonce != expected_nonce:
                return False

            # Re-derive challenge (Fiat-Shamir)
            ctx = f"{ctx_str}:{nonce}".encode()
            e_check = _h_int(R.to_bytes(_QBYTES, "big"), Y.to_bytes(_QBYTES, "big"), ctx)
            if e_check != e:
                return False

            # Verify: g^s * Y^e mod p == R
            lhs = pow(_G, s, _P) * pow(Y, e, _P) % _P
            return lhs == R
        except (KeyError, ValueError, TypeError):
            return False

    # ------------------------------------------------------------------
    # Backward-compatible HMAC API (deprecated; kept for tests)
    # ------------------------------------------------------------------
    @staticmethod
    def generate_proof(nonce: str, directory_hash: str, secret_key: str) -> str:
        """[DEPRECATED] Generate HMAC-SHA256 proof. Use generate_zk_proof instead."""
        warnings.warn(
            "ZKPoA.generate_proof (HMAC-SHA256) is deprecated. "
            "Use generate_zk_proof for a real zero-knowledge proof.",
            DeprecationWarning,
            stacklevel=2,
        )
        message = f"{directory_hash}:{nonce}".encode()
        key = secret_key.encode("utf-8")
        return hmac.new(key, message, hashlib.sha256).hexdigest()

    @staticmethod
    def verify_proof(proof: str, nonce: str, expected_hash: str, secret_key: str) -> bool:
        """[DEPRECATED] Verify HMAC-SHA256 proof. Use verify_zk_proof instead."""
        warnings.warn(
            "ZKPoA.verify_proof (HMAC-SHA256) is deprecated. "
            "Use verify_zk_proof for a real zero-knowledge proof.",
            DeprecationWarning,
            stacklevel=2,
        )
        expected_proof = ZKPoA.generate_proof(nonce, expected_hash, secret_key)
        return hmac.compare_digest(proof, expected_proof)
