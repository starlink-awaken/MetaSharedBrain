import sys
from pathlib import Path

# Add the cortex system to path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "cortex"))

from residual_extractor import ResidualExtractor


def test_sanitize_transcript():
    extractor = ResidualExtractor()
    transcript = "User test@example.com connected from 192.168.1.1."
    sanitized = extractor.sanitize_transcript(transcript)
    assert "test@example.com" not in sanitized
    assert "192.168.1.1" not in sanitized
    assert "[EMAIL]" in sanitized
    assert "[IP]" in sanitized


def test_extract_traits():
    extractor = ResidualExtractor()
    traits = extractor.extract_traits("some text")
    assert len(traits) == 3
    assert "Uses terse bullet points" in traits
