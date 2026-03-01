import os
import sys

sys.path.append(os.path.abspath('10-support/01-scripts'))

try:
    from behavioral_fingerprint import FingerprintLogger
except ImportError:
    FingerprintLogger = None


def test_fingerprint_recording():
    storage = 'tests/test_fingerprints_tmp.json'
    # Clean up any prior run
    import os
    if os.path.exists(storage):
        os.remove(storage)
    logger = FingerprintLogger(storage_path=storage)
    logger.log_event(agent_id='@worker-test', action='READ', target='SOUL.md')
    events = logger.get_events(agent_id='@worker-test')
    assert len(events) == 1
    assert events[0]['action'] == 'READ'
    # Cleanup
    if os.path.exists(storage):
        os.remove(storage)
