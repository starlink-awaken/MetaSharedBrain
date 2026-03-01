from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError

import pytest
from event_bus.kpi.alerts import KPIAlert, KPIAlertManager, KPIAlertSeverity, get_kpi_alert_manager
from event_bus.kpi.trend import KPITrend, TrendDirection


class FakeRouter:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.published: list[object] = []
        self.publish_calls = 0
        self.route_calls = 0

    def publish(self, envelope: object) -> list[object]:
        if self.fail:
            raise RuntimeError("publish failed")
        self.publish_calls += 1
        self.published.append(envelope)
        return []

    def route(self, envelope: object) -> list[object]:
        self.route_calls += 1
        return []


def _trend(
    *,
    kpi_name: str = "throughput",
    degradation_ratio: float = 0.1,
    exceeds_tolerance: bool = False,
    direction: TrendDirection = TrendDirection.DEGRADING,
    previous_baseline_id: str = "KPI-BASELINE-000001",
    current_baseline_id: str = "KPI-BASELINE-000002",
) -> KPITrend:
    return KPITrend(
        kpi_name=kpi_name,
        unit="ratio",
        threshold_operator=">=",
        threshold=0.9,
        previous_value=1.0,
        current_value=0.9,
        delta=-0.1,
        percentage_change=-0.1,
        degradation_ratio=degradation_ratio,
        direction=direction,
        exceeds_tolerance=exceeds_tolerance,
        tolerance=0.2,
        previous_baseline_id=previous_baseline_id,
        current_baseline_id=current_baseline_id,
    )


def test_kpi_alert_is_frozen() -> None:
    alert = KPIAlert(
        alert_id="KPI-ALERT-throughput-000002-000001",
        severity=KPIAlertSeverity.WARN,
        kpi_name="throughput",
        trend_summary="summary",
        escalation_level=0,
        created_at=1.0,
        last_seen_at=1.0,
        status="active",
        trend_depth=0.1,
        exceeds_tolerance=False,
        baseline_pair=("KPI-BASELINE-000001", "KPI-BASELINE-000002"),
    )
    with pytest.raises(FrozenInstanceError):
        alert.status = "resolved"  # type: ignore[misc]


def test_check_alerts_generates_warn_for_non_exceeding_degradation() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    alerts = manager.check_alerts((_trend(degradation_ratio=0.1, exceeds_tolerance=False),))

    assert len(alerts) == 1
    assert alerts[0].severity is KPIAlertSeverity.WARN
    assert alerts[0].escalation_level == 0


def test_check_alerts_generates_info_for_zero_depth_non_exceeding() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    alerts = manager.check_alerts((_trend(degradation_ratio=0.0, exceeds_tolerance=False),))

    assert len(alerts) == 1
    assert alerts[0].severity is KPIAlertSeverity.INFO


def test_check_alerts_generates_error_for_exceeding_with_moderate_depth() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    alerts = manager.check_alerts((_trend(degradation_ratio=0.4, exceeds_tolerance=True),))

    assert len(alerts) == 1
    assert alerts[0].severity is KPIAlertSeverity.ERROR


def test_check_alerts_generates_critical_for_exceeding_with_deep_ratio() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    alerts = manager.check_alerts((_trend(degradation_ratio=1.0, exceeds_tolerance=True),))

    assert len(alerts) == 1
    assert alerts[0].severity is KPIAlertSeverity.CRITICAL


def test_check_alerts_escalates_unresolved_alerts_over_time() -> None:
    now = {"value": 1000.0}
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: now["value"])
    trend = _trend(kpi_name="throughput", degradation_ratio=0.4, exceeds_tolerance=True)

    first = manager.check_alerts((trend,))[0]
    now["value"] = 2000.0
    second = manager.check_alerts((trend,))[0]

    assert first.alert_id == second.alert_id
    assert second.escalation_level >= 2
    assert second.severity is KPIAlertSeverity.CRITICAL


def test_check_alerts_applies_300s_dedup_window_per_kpi() -> None:
    now = {"value": 1000.0}
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: now["value"])
    trend = _trend(kpi_name="throughput", degradation_ratio=0.3, exceeds_tolerance=True)

    first = manager.check_alerts((trend,))
    now["value"] = 1200.0
    second = manager.check_alerts((trend,))
    now["value"] = 1301.0
    third = manager.check_alerts((trend,))

    assert len(first) == 1
    assert second == ()
    assert len(third) == 1


def test_check_alerts_removes_resolved_kpi_from_active_registry() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    manager.check_alerts((_trend(kpi_name="throughput"),))
    assert "throughput" in manager.active_alerts()

    manager.check_alerts(())
    assert "throughput" not in manager.active_alerts()


def test_check_alerts_skips_non_degrading_non_exceeding_trend() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    stable_trend = _trend(
        direction=TrendDirection.STABLE, degradation_ratio=0.0, exceeds_tolerance=False
    )

    alerts = manager.check_alerts((stable_trend,))
    assert alerts == ()


def test_alert_id_is_unique_and_traceable_to_trend() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)

    t1 = _trend(
        kpi_name="throughput",
        previous_baseline_id="KPI-BASELINE-000101",
        current_baseline_id="KPI-BASELINE-000111",
    )
    t2 = _trend(
        kpi_name="latency",
        previous_baseline_id="KPI-BASELINE-000102",
        current_baseline_id="KPI-BASELINE-000112",
    )
    a1, a2 = manager.check_alerts((t1, t2))

    assert a1.alert_id != a2.alert_id
    assert "throughput" in a1.alert_id
    assert "000111" in a1.alert_id
    assert "1000" in a1.alert_id
    assert "latency" in a2.alert_id
    assert "000112" in a2.alert_id
    assert "1000" in a2.alert_id


def test_check_alerts_concurrent_updates_keep_single_active_state_per_kpi() -> None:
    manager = KPIAlertManager(router=FakeRouter(), time_provider=lambda: 1000.0)
    trend = _trend(kpi_name="throughput", current_baseline_id="KPI-BASELINE-000201")

    def run_once(_: int) -> tuple[str, ...]:
        alerts = manager.check_alerts((trend,))
        return tuple(alert.alert_id for alert in alerts)

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(run_once, range(24)))

    active = manager.active_alerts()
    assert tuple(active.keys()) == ("throughput",)
    non_empty = [ids for ids in results if ids]
    assert non_empty
    assert all(ids == non_empty[0] for ids in non_empty)


def test_check_alerts_publishes_status_update_to_context_bus() -> None:
    router = FakeRouter()
    manager = KPIAlertManager(router=router, time_provider=lambda: 1000.0)

    alerts = manager.check_alerts((_trend(kpi_name="throughput"),))
    assert len(alerts) == 1
    assert len(router.published) == 1
    assert router.publish_calls == 1
    assert router.route_calls == 0

    envelope = router.published[0]
    assert envelope.message_type == "STATUS_UPDATE"
    assert envelope.payload["channel"] == "kpi.alerts"
    assert envelope.payload["event"] == "KPI_ALERT"
    assert envelope.payload["kpi_name"] == "throughput"


def test_check_alerts_ignores_bus_publish_failure() -> None:
    manager = KPIAlertManager(router=FakeRouter(fail=True), time_provider=lambda: 1000.0)
    alerts = manager.check_alerts((_trend(kpi_name="throughput"),))
    assert len(alerts) == 1


def test_get_kpi_alert_manager_returns_singleton() -> None:
    import event_bus.kpi.alerts as alerts_module

    alerts_module._alert_manager = None
    first = get_kpi_alert_manager()
    second = get_kpi_alert_manager()
    assert first is second


def test_get_kpi_alert_manager_is_thread_safe_singleton() -> None:
    import event_bus.kpi.alerts as alerts_module

    alerts_module._alert_manager = None

    def load_one(_: int) -> int:
        return id(get_kpi_alert_manager())

    with ThreadPoolExecutor(max_workers=8) as executor:
        ids = list(executor.map(load_one, range(24)))

    assert len(set(ids)) == 1
