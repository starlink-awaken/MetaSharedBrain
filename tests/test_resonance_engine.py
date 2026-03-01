import os
import sys

# Add scripts path
sys.path.append(os.path.abspath('10-support/01-scripts'))

from resonance_engine import IntentCapture, Mutation, SafetyInterceptor


def test_intent_capture_layer_detection():
    ic = IntentCapture()
    mutation = Mutation(path='02-heaven/01-being/prime-axiom.md', action='UPDATE')
    intent = ic.analyze(mutation)
    assert intent['layer'] == 'L0'
    assert intent['pillar'] == '02-heaven'

def test_index_update_idempotency(tmp_path):
    from resonance_engine import IndexUpdater

    # Create a mock index file
    index_file = tmp_path / "INDEX.md"
    index_file.write_text("# Index\n\n## Section\n- Item 1\n")

    updater = IndexUpdater()

    # Update first time
    updater.update(str(index_file), "## Section", "- New Item")
    content_1 = index_file.read_text()
    assert "- New Item" in content_1

    # Update second time (should be idempotent)
    updater.update(str(index_file), "## Section", "- New Item")
    content_2 = index_file.read_text()
    assert content_1 == content_2
    assert content_2.count("- New Item") == 1

def test_safety_interceptor_logic():
    si = SafetyInterceptor()

    # L0 is High-Impact
    assert si.needs_confirmation('L0') is True
    # L2 is High-Impact
    assert si.needs_confirmation('L2') is True
    # L3 is Low-Impact
    assert si.needs_confirmation('L3') is False
    # L4 is Low-Impact
    assert si.needs_confirmation('L4') is False
