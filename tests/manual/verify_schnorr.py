import os
import sys

sys.path.append(os.path.abspath('10-support/01-scripts'))
from schnorr_lite import SchnorrLite


def test_schnorr_logic():
    sl = SchnorrLite(secret_key='test-secret')
    proof = sl.generate_proof('@worker-1', 'intent-hash-xyz')
    assert sl.verify_proof('@worker-1', 'intent-hash-xyz', proof) is True
    assert sl.verify_proof('@worker-1', 'wrong-intent', proof) is False

if __name__ == '__main__':
    test_schnorr_logic()
    print('Schnorr Logic Verified.')
