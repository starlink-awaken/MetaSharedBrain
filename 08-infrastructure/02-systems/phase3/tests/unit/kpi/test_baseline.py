from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from types import MappingProxyType

import pytest
from event_bus.bus.telemetry import BusTelemetry, ChannelMetrics
from event_bus.kpi.baseline import (
    PRIMARY_KPIS,
    SECONDARY_KPIS,
    TERTIARY_KPIS,
    KPIBaseline,
    KPIBaselineCollector,
    KPIValue,
    get_kpi_collector,
)
from event_bus.squads.telemetry import SquadTelemetry


class StubBusTelemetry:
    def __init__(self, metrics: dict[str, ChannelMetrics]) -> None:
        self._metrics = metrics
        self.calls = 0

    def get_all_metrics(self) -> dict[str, ChannelMetrics]:
        self.calls += 1
        return dict(self._metrics)


class StubSquadTelemetry:
    def __init__(self, summary: dict[str, float | int]) -> None:
        self._summary = summary
        self.calls = 0

    def get_summary(self) -> dict[str, float | int]:
        self.calls += 1
        return dict(self._summary)


def _channel(
    name: str,
    *,
    total_published: int,
    total_delivered: int,
    total_acknowledged: int,
    total_dlq: int,
    avg_latency_ms: float,
) -> ChannelMetrics:
    return ChannelMetrics(
        channel=name,
        total_published=total_published,
        total_delivered=total_delivered,
        total_acknowledged=total_acknowledged,
        total_dlq=total_dlq,
        avg_latency_ms=avg_latency_ms,
        p95_latency_ms=avg_latency_ms,
        delivery_rate=0.0,
        ack_rate=0.0,
    )


def _make_value(name: str, value: float = 1.0) -> KPIValue:
    return KPIValue(
        name=name,
        value=value,
        unit="ratio",
        evidence_refs=(f"ref:{name}",),
        collected_at=1.0,
        threshold_operator=">=",
        threshold=0.5,
    )


def _make_baseline() -> KPIBaseline:
    return KPIBaseline(
        baseline_id="KPI-BASELINE-000001",
        collected_at=1.0,
        primary=tuple(_make_value(name) for name in PRIMARY_KPIS),
        secondary=tuple(_make_value(name) for name in SECONDARY_KPIS),
        tertiary=tuple(_make_value(name) for name in TERTIARY_KPIS),
        evidence_refs=("root:1",),
        metadata={"source": "test"},
    )


def test_kpi_value_is_frozen() -> None:
    item = _make_value("throughput")
    with pytest.raises(FrozenInstanceError):
        item.value = 2.0  # type: ignore[misc]


def test_kpi_value_rejects_invalid_threshold_operator() -> None:
    with pytest.raises(ValueError, match="threshold_operator"):
        KPIValue(
            name="throughput",
            value=1.0,
            unit="messages",
            evidence_refs=("r",),
            collected_at=1.0,
            threshold_operator="!=",
            threshold=0.9,
        )


def test_kpi_value_rejects_empty_evidence_refs() -> None:
    with pytest.raises(ValueError, match="evidence_refs"):
        KPIValue(
            name="throughput",
            value=1.0,
            unit="messages",
            evidence_refs=(),
            collected_at=1.0,
            threshold_operator=">=",
            threshold=0.9,
        )


def test_kpi_value_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="name"):
        KPIValue(
            name="",
            value=1.0,
            unit="ratio",
            evidence_refs=("r",),
            collected_at=1.0,
            threshold_operator=">=",
            threshold=0.9,
        )


def test_kpi_baseline_is_frozen() -> None:
    baseline = _make_baseline()
    with pytest.raises(FrozenInstanceError):
        baseline.baseline_id = "KPI-BASELINE-999999"  # type: ignore[misc]


def test_kpi_baseline_requires_exact_primary_kpis() -> None:
    wrong_primary = (_make_value("throughput"),)
    with pytest.raises(ValueError, match="primary"):
        KPIBaseline(
            baseline_id="KPI-BASELINE-000001",
            collected_at=1.0,
            primary=wrong_primary,
            secondary=tuple(_make_value(name) for name in SECONDARY_KPIS),
            tertiary=tuple(_make_value(name) for name in TERTIARY_KPIS),
            evidence_refs=("root:1",),
            metadata={},
        )


def test_kpi_baseline_as_mapping_contains_all_kpis() -> None:
    mapping = _make_baseline().as_mapping()
    assert set(mapping.keys()) == set(PRIMARY_KPIS + SECONDARY_KPIS + TERTIARY_KPIS)


def test_kpi_baseline_rejects_non_mapping_metadata() -> None:
    with pytest.raises(ValueError, match="metadata"):
        KPIBaseline(
            baseline_id="KPI-BASELINE-000001",
            collected_at=1.0,
            primary=tuple(_make_value(name) for name in PRIMARY_KPIS),
            secondary=tuple(_make_value(name) for name in SECONDARY_KPIS),
            tertiary=tuple(_make_value(name) for name in TERTIARY_KPIS),
            evidence_refs=("root:1",),
            metadata=42,  # type: ignore[arg-type]
        )


def test_collect_baseline_with_stub_summaries_produces_expected_kpis() -> None:
    bus = StubBusTelemetry(
        {
            "task.events": _channel(
                "task.events",
                total_published=10,
                total_delivered=8,
                total_acknowledged=7,
                total_dlq=2,
                avg_latency_ms=200.0,
            ),
            "rfc.events": _channel(
                "rfc.events",
                total_published=5,
                total_delivered=4,
                total_acknowledged=2,
                total_dlq=1,
                avg_latency_ms=300.0,
            ),
        }
    )
    squad = StubSquadTelemetry(
        {
            "avg_completion_rate": 0.5,
            "avg_cci_utilization": 0.8,
            "avg_formation_time_seconds": 3.2,
            "total_squads": 4,
        }
    )
    collector = KPIBaselineCollector(
        bus_telemetry=bus,
        squad_telemetry=squad,
        time_provider=lambda: 100.0,
    )

    baseline = collector.collect_baseline()
    values = baseline.as_mapping()
    assert values["throughput"].value == pytest.approx(12.0 / 15.0)
    assert values["latency"].value == pytest.approx((200.0 * 8 + 300.0 * 4) / 12.0)
    assert values["error_rate"].value == pytest.approx(3.0 / 15.0)
    assert values["cci_utilization"].value == pytest.approx(0.8)
    assert values["squad_formation_time"].value == pytest.approx(3.2)
    assert values["audit_coverage"].value == pytest.approx(((9.0 / 12.0) + 0.5) / 2.0)
    assert values["waiver_rate"].value == pytest.approx(3.0 / (9.0 + 3.0))
    assert bus.calls == 1
    assert squad.calls == 1


def test_collect_baseline_uses_real_telemetry_objects() -> None:
    bus = BusTelemetry()
    squad = SquadTelemetry()

    bus.record_publish("EVT-20260220-701", "task.*", "TASK_ASSIGNED")
    bus.record_delivery("EVT-20260220-701")
    bus.record_ack("EVT-20260220-701")
    bus.record_publish("EVT-20260220-702", "task.*", "TASK_ASSIGNED")
    bus.record_dlq("EVT-20260220-702")

    squad.record_formation("SQD-abc123-001", 2.0)
    squad.record_completion("SQD-abc123-001", True)
    squad.record_cci("SQD-abc123-001", 0.6)

    collector = KPIBaselineCollector(bus_telemetry=bus, squad_telemetry=squad)
    baseline = collector.collect_baseline()
    assert isinstance(baseline, KPIBaseline)
    assert {item.name for item in baseline.primary} == set(PRIMARY_KPIS)


def test_collect_baseline_merges_evidence_refs_unique_and_sorted() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    baseline = collector.collect_baseline()
    assert baseline.evidence_refs == tuple(dict.fromkeys(baseline.evidence_refs).keys())
    assert "bus.metrics.*.total_delivered" in baseline.evidence_refs
    assert "squad.summary.avg_completion_rate" in baseline.evidence_refs


def test_collector_history_and_latest_baseline() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 10.0,
    )
    first = collector.collect_baseline()
    second = collector.collect_baseline()
    history = collector.get_snapshots()

    assert len(history) == 2
    assert history[0] is first
    assert collector.get_latest() is second


def test_collector_reset_clears_history_and_resets_counter() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 10.0,
    )
    collector.collect_baseline()
    collector.reset()

    assert collector.get_snapshots() == ()
    fresh = collector.collect_baseline()
    assert fresh.baseline_id == "KPI-BASELINE-000001"


def test_collect_baseline_empty_summaries_fall_back_to_zeros() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    values = collector.collect_baseline().as_mapping()
    assert values["throughput"].value == 0.0
    assert values["latency"].value == 0.0
    assert values["error_rate"].value == 0.0
    assert values["waiver_rate"].value == 0.0


def test_collect_baseline_clamps_ratio_metrics_to_unit_interval() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry(
            {
                "task.events": _channel(
                    "task.events",
                    total_published=0,
                    total_delivered=1,
                    total_acknowledged=4,
                    total_dlq=2,
                    avg_latency_ms=1.0,
                )
            }
        ),
        squad_telemetry=StubSquadTelemetry({"avg_completion_rate": -2.0}),
        time_provider=lambda: 1.0,
    )
    values = collector.collect_baseline().as_mapping()
    assert values["audit_coverage"].value == pytest.approx(0.5)


def test_collect_baseline_handles_non_finite_numbers_fail_closed() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry(
            {
                "task.events": _channel(
                    "task.events",
                    total_published=2,
                    total_delivered=2,
                    total_acknowledged=2,
                    total_dlq=0,
                    avg_latency_ms=float("inf"),
                )
            }
        ),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    baseline = collector.collect_baseline()
    assert baseline.as_mapping()["latency"].value == 0.0


def test_collect_baseline_keeps_metadata_as_mapping_proxy() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    baseline = collector.collect_baseline(metadata={"source": "pipeline", "build": 7})
    assert isinstance(baseline.metadata, MappingProxyType)
    assert baseline.metadata["source"] == "pipeline"


def test_collect_baseline_copies_metadata_snapshot() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    metadata = {"build": 7}
    baseline = collector.collect_baseline(metadata=metadata)
    metadata["build"] = 8
    assert baseline.metadata["build"] == 7


def test_collect_baseline_with_invalid_timestamp_raises() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 0.0,
    )
    with pytest.raises(ValueError, match="collected_at"):
        collector.collect_baseline()


def test_threshold_resolution_for_latency_uses_milliseconds() -> None:
    operator, threshold = KPIBaselineCollector._resolve_threshold("latency")
    assert operator == "<="
    assert threshold == pytest.approx(2000.0)


def test_threshold_resolution_unknown_kpi_raises() -> None:
    with pytest.raises(ValueError, match="Unknown KPI"):
        KPIBaselineCollector._resolve_threshold("mystery")


def test_baseline_id_increments_monotonically() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    ids = [collector.collect_baseline().baseline_id for _ in range(3)]
    assert ids == [
        "KPI-BASELINE-000001",
        "KPI-BASELINE-000002",
        "KPI-BASELINE-000003",
    ]


def test_waiver_rate_divide_by_zero_safe() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry(
            {
                "task.events": _channel(
                    "task.events",
                    total_published=0,
                    total_delivered=0,
                    total_acknowledged=0,
                    total_dlq=0,
                    avg_latency_ms=0.0,
                )
            }
        ),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 1.0,
    )
    values = collector.collect_baseline().as_mapping()
    assert values["waiver_rate"].value == pytest.approx(0.0)


def test_audit_coverage_uses_bus_and_squad_sources() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry(
            {
                "task.events": _channel(
                    "task.events",
                    total_published=10,
                    total_delivered=10,
                    total_acknowledged=8,
                    total_dlq=0,
                    avg_latency_ms=1.0,
                )
            }
        ),
        squad_telemetry=StubSquadTelemetry({"avg_completion_rate": 0.6}),
        time_provider=lambda: 1.0,
    )
    values = collector.collect_baseline().as_mapping()
    assert values["audit_coverage"].value == pytest.approx(0.7)


def test_get_kpi_collector_returns_singleton_instance() -> None:
    import event_bus.kpi.baseline as baseline_module

    baseline_module._collector = None
    first = get_kpi_collector()
    second = get_kpi_collector()
    assert first is second


def test_get_kpi_collector_is_thread_safe_singleton() -> None:
    import event_bus.kpi.baseline as baseline_module

    baseline_module._collector = None
    lock = threading.Lock()
    ids: list[int] = []

    def worker() -> None:
        instance = get_kpi_collector()
        with lock:
            ids.append(id(instance))

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda _: worker(), range(32)))

    assert len(set(ids)) == 1


def test_collect_baseline_is_thread_safe_for_concurrent_calls() -> None:
    collector = KPIBaselineCollector(
        bus_telemetry=StubBusTelemetry({}),
        squad_telemetry=StubSquadTelemetry({}),
        time_provider=lambda: 5.0,
    )

    def collect_one(_: int) -> str:
        return collector.collect_baseline().baseline_id

    with ThreadPoolExecutor(max_workers=10) as executor:
        baseline_ids = list(executor.map(collect_one, range(40)))

    assert len(set(baseline_ids)) == 40
    assert len(collector.get_snapshots()) == 40


def test_aggregate_bus_metrics_sums_and_weights_latency() -> None:
    aggregate = KPIBaselineCollector._aggregate_bus_metrics(
        {
            "a": _channel(
                "a",
                total_published=3,
                total_delivered=2,
                total_acknowledged=1,
                total_dlq=1,
                avg_latency_ms=100.0,
            ),
            "b": _channel(
                "b",
                total_published=5,
                total_delivered=4,
                total_acknowledged=4,
                total_dlq=0,
                avg_latency_ms=250.0,
            ),
        }
    )
    assert aggregate.total_published == pytest.approx(8.0)
    assert aggregate.total_delivered == pytest.approx(6.0)
    assert aggregate.total_acknowledged == pytest.approx(5.0)
    assert aggregate.total_dlq == pytest.approx(1.0)
    assert aggregate.avg_latency_ms == pytest.approx((100.0 * 2 + 250.0 * 4) / 6.0)


def test_aggregate_bus_metrics_handles_empty_input() -> None:
    aggregate = KPIBaselineCollector._aggregate_bus_metrics({})
    assert aggregate.total_published == 0.0
    assert aggregate.avg_latency_ms == 0.0
