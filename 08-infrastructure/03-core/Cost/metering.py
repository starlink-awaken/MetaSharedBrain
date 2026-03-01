"""Metering middleware for M8 Cost Ledger.

Provides lightweight token and resource measurements for cost accounting.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone

DEFAULT_MODEL = "gpt-4o"
DEFAULT_FALLBACK_ENCODING = "cl100k_base"


def _require_tiktoken():
    try:
        import tiktoken  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "tiktoken is required for token metering. Install with: pip install tiktoken"
        ) from exc
    return tiktoken


def _require_psutil():
    try:
        import psutil  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "psutil is required for resource metering. Install with: pip install psutil"
        ) from exc
    return psutil


@dataclass(frozen=True)
class TokenMeasurement:
    model: str
    tokens: int


@dataclass(frozen=True)
class ResourceMeasurement:
    cpu_percent: float
    rss_bytes: int
    vms_bytes: int


@dataclass(frozen=True)
class MeteringSnapshot:
    timestamp: str
    tokens: TokenMeasurement
    resources: ResourceMeasurement
    duration_ms: float


def count_tokens(text: str, model: str = DEFAULT_MODEL) -> TokenMeasurement:
    """Count tokens for a given text input."""
    if not isinstance(text, str) or not text:
        return TokenMeasurement(model=model, tokens=0)

    tiktoken = _require_tiktoken()
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding(DEFAULT_FALLBACK_ENCODING)

    token_count = len(encoding.encode(text))
    return TokenMeasurement(model=model, tokens=token_count)


def sample_resources(cpu_interval: float = 0.0) -> ResourceMeasurement:
    """Sample current process CPU and memory usage."""
    psutil = _require_psutil()
    process = psutil.Process(os.getpid())

    cpu_percent = process.cpu_percent(interval=cpu_interval)
    memory_info = process.memory_info()

    return ResourceMeasurement(
        cpu_percent=cpu_percent,
        rss_bytes=memory_info.rss,
        vms_bytes=memory_info.vms,
    )


def measure_text(
    text: str,
    model: str = DEFAULT_MODEL,
    cpu_interval: float = 0.0,
) -> MeteringSnapshot:
    """Measure token and resource usage for a text input."""
    start = time.perf_counter()
    tokens = count_tokens(text, model=model)
    resources = sample_resources(cpu_interval=cpu_interval)
    duration_ms = (time.perf_counter() - start) * 1000

    timestamp = datetime.now(timezone.utc).isoformat()
    return MeteringSnapshot(
        timestamp=timestamp,
        tokens=tokens,
        resources=resources,
        duration_ms=duration_ms,
    )


def _main() -> int:
    """Quick smoke test when run as a script."""
    snapshot = measure_text("SharedBrain cost metering")
    print(snapshot)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(_main())
