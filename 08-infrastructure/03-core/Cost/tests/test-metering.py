import pytest
from Infrastructure.Cost import metering

tiktoken = pytest.importorskip("tiktoken")
psutil = pytest.importorskip("psutil")


def test_count_tokens_basic():
    result = metering.count_tokens("hello world")
    assert result.tokens > 0
    assert result.model


def test_sample_resources_basic():
    result = metering.sample_resources()
    assert result.rss_bytes > 0
    assert result.vms_bytes >= result.rss_bytes


def test_measure_text_snapshot():
    snapshot = metering.measure_text("SharedBrain")
    assert snapshot.tokens.tokens > 0
    assert snapshot.duration_ms >= 0
