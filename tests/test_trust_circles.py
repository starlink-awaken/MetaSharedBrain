import os
import sys

# Add scripts path
sys.path.append(os.path.abspath('10-support/01-scripts'))

# Mock implementations for initial TDD
try:
    from trust_circle_factory import CircleFactory, TrustCircle
except ImportError:
    CircleFactory = None
    TrustCircle = None


def test_circle_creation():
    factory = CircleFactory()
    circle = factory.create_circle(track_id='test_track_2026', allowed_layers=['L3', 'L4'])
    assert circle.track_id == 'test_track_2026'
    assert 'L3' in circle.allowed_layers
    assert circle.is_active is True


def test_circle_path_validation():
    factory = CircleFactory()
    circle = factory.create_circle(track_id='test_track', allowed_paths=['06-context/20-projects/'])
    assert circle.can_access('06-context/20-projects/plan.md') is True
    assert circle.can_access('02-heaven/meta-rules.md') is False
