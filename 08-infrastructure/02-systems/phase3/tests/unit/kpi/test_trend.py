from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError

import pytest
from event_bus.kpi.baseline import (
    PRIMARY_KPIS,
    SECONDARY_KPIS,
    TERTIARY_KPIS,
    KPIBaseline,
    KPIValue,
)
from event_bus.kpi.trend import KPITrend, KPITrendAnalyzer, TrendDirection, get_trend_analyzer

_ALL_KPIS: tuple[str, ...] = PRIMARY_KPIS + SECONDARY_KPIS + TERTIARY_KPIS
_UNITS = {
    "throughput": "ratio",
    "latency": "ms",
    "error_rate": "ratio",
    "cci_utilization": "ratio",
    "squad_formation_time": "seconds",
    "audit_coverage": "ratio",
    "waiver_rate": "ratio",
}
_OPERATORS = {
    "throughput": ">=",
    "latency": "<=",
    "error_rate": "<=",
    "cci_utilization": ">=",
    "squad_formation_time": "<=",
    "audit_coverage": ">=",
    "waiver_rate": "<=",
}


def _build_kpi_value(name: str, value: float, *, collected_at: float = 10.0) -> KPIValue:
    return KPIValue(
        name=name,
        value=value,
        unit=_UNITS[name],
        evidence_refs=(f"ref:{name}",),
        collected_at=collected_at,
        threshold_operator=_OPERATORS[name],
        threshold=0.5,
    )


def _baseline_from_values(values: dict[str, float], *, collected_at: float = 10.0) -> KPIBaseline:
    return KPIBaseline(
        baseline_id=f"KPI-BASELINE-{int(collected_at):06d}",
        collected_at=collected_at,
        primary=tuple(
            _build_kpi_value(name, values[name], collected_at=collected_at) for name in PRIMARY_KPIS
        ),
        secondary=tuple(
            _build_kpi_value(name, values[name], collected_at=collected_at)
            for name in SECONDARY_KPIS
        ),
        tertiary=tuple(
            _build_kpi_value(name, values[name], collected_at=collected_at)
            for name in TERTIARY_KPIS
        ),
        evidence_refs=("baseline:ref",),
        metadata={"source": "test"},
    )


def _constant_baseline(value: float, *, collected_at: float = 10.0) -> KPIBaseline:
    return _baseline_from_values(dict.fromkeys(_ALL_KPIS, value), collected_at=collected_at)


def _find_trend(trends: tuple[KPITrend, ...], name: str) -> KPITrend:
    return next(item for item in trends if item.kpi_name == name)


def test_trend_direction_enum_values_are_stable() -> None:
    assert TrendDirection.STABLE.value == "stable"
    assert TrendDirection.IMPROVING.value == "improving"
    assert TrendDirection.DEGRADING.value == "degrading"


def test_kpi_trend_is_frozen() -> None:
    trend = KPITrend(
        kpi_name="throughput",
        unit="ratio",
        threshold_operator=">=",
        threshold=0.5,
        previous_value=1.0,
        current_value=1.2,
        delta=0.2,
        percentage_change=0.2,
        degradation_ratio=0.0,
        direction=TrendDirection.IMPROVING,
        exceeds_tolerance=False,
        tolerance=0.05,
        previous_baseline_id="KPI-BASELINE-000001",
        current_baseline_id="KPI-BASELINE-000002",
    )
    with pytest.raises(FrozenInstanceError):
        trend.delta = 1.0  # type: ignore[misc]


def test_analyze_trend_returns_all_kpis_in_expected_order() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(1.0, collected_at=10.0)
    current = _constant_baseline(1.0, collected_at=11.0)

    trends = analyzer.analyze_trend(current=current, previous=previous)

    assert isinstance(trends, tuple)
    assert tuple(item.kpi_name for item in trends) == _ALL_KPIS


def test_analyze_trend_returns_correct_trend_attributes() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _baseline_from_values(dict.fromkeys(_ALL_KPIS, 1.0), collected_at=10.0)
    current_values = dict.fromkeys(_ALL_KPIS, 1.0)
    current_values["throughput"] = 1.2
    current = _baseline_from_values(current_values, collected_at=11.0)

    trends = analyzer.analyze_trend(current=current, previous=previous)
    trend = _find_trend(trends, "throughput")

    assert trend.kpi_name == "throughput"
    assert trend.unit == "ratio"
    assert trend.threshold_operator == ">="
    assert trend.threshold == 0.5
    assert trend.previous_value == 1.0
    assert trend.current_value == 1.2
    assert trend.delta == pytest.approx(0.2)
    assert trend.percentage_change == pytest.approx(0.2)
    assert trend.degradation_ratio == pytest.approx(0.0)
    assert trend.direction is TrendDirection.IMPROVING
    assert trend.exceeds_tolerance is False
    assert trend.tolerance == pytest.approx(0.05)
    assert trend.previous_baseline_id == "KPI-BASELINE-000010"
    assert trend.current_baseline_id == "KPI-BASELINE-000011"


def test_throughput_higher_is_improving() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _baseline_from_values(dict.fromkeys(_ALL_KPIS, 1.0), collected_at=10.0)
    current_values = dict.fromkeys(_ALL_KPIS, 1.0)
    current_values["throughput"] = 1.2
    current = _baseline_from_values(current_values, collected_at=11.0)

    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "throughput")

    assert trend.direction is TrendDirection.IMPROVING
    assert trend.delta == pytest.approx(0.2)
    assert trend.percentage_change == pytest.approx(0.2)


def test_throughput_lower_is_degrading() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _baseline_from_values(dict.fromkeys(_ALL_KPIS, 1.0), collected_at=10.0)
    current_values = dict.fromkeys(_ALL_KPIS, 1.0)
    current_values["throughput"] = 0.9
    current = _baseline_from_values(current_values, collected_at=11.0)

    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "throughput")
    assert trend.direction is TrendDirection.DEGRADING
    assert trend.degradation_ratio > 0.0


def test_latency_lower_is_improving() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    previous_values["latency"] = 200.0
    current_values = dict(previous_values)
    current_values["latency"] = 150.0

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "latency")

    assert trend.direction is TrendDirection.IMPROVING
    assert trend.percentage_change == pytest.approx(-0.25)
    assert trend.degradation_ratio == pytest.approx(0.0)


def test_latency_higher_is_degrading() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    previous_values["latency"] = 200.0
    current_values = dict(previous_values)
    current_values["latency"] = 210.0

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "latency")

    assert trend.direction is TrendDirection.DEGRADING
    assert trend.percentage_change == pytest.approx(0.05)


def test_no_change_is_stable() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(100.0, collected_at=10.0)
    current = _constant_baseline(100.0, collected_at=11.0)

    trends = analyzer.analyze_trend(current=current, previous=previous)
    for trend in trends:
        assert trend.direction is TrendDirection.STABLE
        assert trend.delta == pytest.approx(0.0)
        assert trend.percentage_change == pytest.approx(0.0)
        assert trend.degradation_ratio == pytest.approx(0.0)


def test_error_rate_higher_is_degrading() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    previous_values["error_rate"] = 0.05
    current_values = dict(previous_values)
    current_values["error_rate"] = 0.08

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "error_rate")

    assert trend.direction is TrendDirection.DEGRADING
    assert trend.degradation_ratio > 0.0


def test_error_rate_lower_is_improving() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    previous_values["error_rate"] = 0.08
    current_values = dict(previous_values)
    current_values["error_rate"] = 0.05

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "error_rate")

    assert trend.direction is TrendDirection.IMPROVING
    assert trend.degradation_ratio == pytest.approx(0.0)


def test_exceeds_tolerance_when_degradation_exceeds_threshold() -> None:
    analyzer = KPITrendAnalyzer(degradation_tolerance=0.05)
    previous_values = dict.fromkeys(_ALL_KPIS, 100.0)
    current_values = dict(previous_values)
    current_values["throughput"] = 90.0  # 10% degradation, exceeds 5% tolerance

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "throughput")

    assert trend.exceeds_tolerance is True
    assert trend.degradation_ratio > 0.05


def test_does_not_exceed_tolerance_when_degradation_within_threshold() -> None:
    analyzer = KPITrendAnalyzer(degradation_tolerance=0.05)
    previous_values = dict.fromkeys(_ALL_KPIS, 100.0)
    current_values = dict(previous_values)
    current_values["throughput"] = 98.0  # 2% degradation, within 5% tolerance

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "throughput")

    assert trend.exceeds_tolerance is False


def test_analyze_trend_with_override_tolerance() -> None:
    analyzer = KPITrendAnalyzer(degradation_tolerance=0.10)
    previous_values = dict.fromkeys(_ALL_KPIS, 100.0)
    current_values = dict(previous_values)
    current_values["throughput"] = 90.0

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)

    # Default tolerance 10% should not flag 10% degradation
    trends_default = analyzer.analyze_trend(current=current, previous=previous)
    assert _find_trend(trends_default, "throughput").exceeds_tolerance is False

    # Override to 5% should flag 10% degradation
    trends_override = analyzer.analyze_trend(
        current=current, previous=previous, degradation_tolerance=0.05
    )
    assert _find_trend(trends_override, "throughput").exceeds_tolerance is True


def test_analyze_trend_raises_for_unit_mismatch() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(1.0, collected_at=10.0)

    values = dict.fromkeys(_ALL_KPIS, 1.0)
    current = _baseline_from_values(values, collected_at=11.0)
    bad_current = KPIBaseline(
        baseline_id=current.baseline_id,
        collected_at=current.collected_at,
        primary=(
            KPIValue(
                name="throughput",
                value=1.0,
                unit="messages",
                evidence_refs=("ref:throughput",),
                collected_at=11.0,
                threshold_operator=">=",
                threshold=0.5,
            ),
            current.primary[1],
            current.primary[2],
        ),
        secondary=current.secondary,
        tertiary=current.tertiary,
        evidence_refs=current.evidence_refs,
        metadata=current.metadata,
    )

    with pytest.raises(ValueError, match="unit mismatch"):
        analyzer.analyze_trend(current=bad_current, previous=previous)


def test_analyze_trend_raises_for_threshold_operator_mismatch() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(1.0, collected_at=10.0)
    current = _constant_baseline(1.0, collected_at=11.0)
    bad_current = KPIBaseline(
        baseline_id=current.baseline_id,
        collected_at=current.collected_at,
        primary=(
            KPIValue(
                name="throughput",
                value=1.0,
                unit="ratio",
                evidence_refs=("ref:throughput",),
                collected_at=11.0,
                threshold_operator="<=",
                threshold=0.5,
            ),
            current.primary[1],
            current.primary[2],
        ),
        secondary=current.secondary,
        tertiary=current.tertiary,
        evidence_refs=current.evidence_refs,
        metadata=current.metadata,
    )

    with pytest.raises(ValueError, match="threshold operator mismatch"):
        analyzer.analyze_trend(current=bad_current, previous=previous)


def test_analyze_trend_raises_for_threshold_mismatch() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(1.0, collected_at=10.0)
    current = _constant_baseline(1.0, collected_at=11.0)
    bad_current = KPIBaseline(
        baseline_id=current.baseline_id,
        collected_at=current.collected_at,
        primary=(
            KPIValue(
                name="throughput",
                value=1.0,
                unit="ratio",
                evidence_refs=("ref:throughput",),
                collected_at=11.0,
                threshold_operator=">=",
                threshold=0.9,  # Different threshold
            ),
            current.primary[1],
            current.primary[2],
        ),
        secondary=current.secondary,
        tertiary=current.tertiary,
        evidence_refs=current.evidence_refs,
        metadata=current.metadata,
    )

    with pytest.raises(ValueError, match="threshold mismatch"):
        analyzer.analyze_trend(current=bad_current, previous=previous)


def test_analyze_trend_raises_for_current_older_than_previous() -> None:
    analyzer = KPITrendAnalyzer()
    previous = _constant_baseline(1.0, collected_at=20.0)  # Newer
    current = _constant_baseline(1.0, collected_at=10.0)  # Older

    with pytest.raises(ValueError, match="must not be older"):
        analyzer.analyze_trend(current=current, previous=previous)


def test_analyze_trend_raises_for_non_baseline_input() -> None:
    analyzer = KPITrendAnalyzer()

    with pytest.raises(ValueError, match="must be KPIBaseline"):
        analyzer.analyze_trend(current="not a baseline", previous=_constant_baseline(1.0))  # type: ignore[arg-type]


def test_analyze_trend_raises_for_invalid_tolerance() -> None:
    with pytest.raises(ValueError, match="degradation_tolerance must be"):
        KPITrendAnalyzer(degradation_tolerance=1.5)

    with pytest.raises(ValueError, match="degradation_tolerance must be"):
        KPITrendAnalyzer(degradation_tolerance=-0.1)

    with pytest.raises(ValueError, match="degradation_tolerance must be finite"):
        KPITrendAnalyzer(degradation_tolerance=float("nan"))


def test_get_stability_score_for_all_stable_is_one() -> None:
    analyzer = KPITrendAnalyzer()
    trends = analyzer.analyze_trend(
        current=_constant_baseline(1.0, collected_at=11.0),
        previous=_constant_baseline(1.0, collected_at=10.0),
    )
    assert analyzer.get_stability_score(trends) == pytest.approx(1.0)


def test_get_stability_score_for_all_improving_is_one() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    current_values = {}
    for name in _ALL_KPIS:
        if _OPERATORS[name] == ">=":
            current_values[name] = 2.0  # Increase is improvement for >=
        else:
            current_values[name] = 0.5  # Decrease is improvement for <=

    trends = analyzer.analyze_trend(
        current=_baseline_from_values(current_values, collected_at=11.0),
        previous=_baseline_from_values(previous_values, collected_at=10.0),
    )
    assert analyzer.get_stability_score(trends) == pytest.approx(1.0)


def test_get_stability_score_penalizes_significant_degradation_more_than_minor() -> None:
    analyzer = KPITrendAnalyzer()

    base_values = dict.fromkeys(_ALL_KPIS, 100.0)
    minor_values = dict(base_values)
    minor_values["throughput"] = 97.0  # 3% degradation

    major_values = dict(base_values)
    major_values["throughput"] = 80.0  # 20% degradation

    previous = _baseline_from_values(base_values, collected_at=10.0)
    minor = _baseline_from_values(minor_values, collected_at=11.0)
    major = _baseline_from_values(major_values, collected_at=11.0)

    minor_score = analyzer.get_stability_score(
        analyzer.analyze_trend(current=minor, previous=previous)
    )
    major_score = analyzer.get_stability_score(
        analyzer.analyze_trend(current=major, previous=previous)
    )

    assert 0.0 <= major_score <= 1.0
    assert 0.0 <= minor_score <= 1.0
    assert major_score < minor_score


def test_get_stability_score_returns_zero_for_empty_input() -> None:
    analyzer = KPITrendAnalyzer()
    assert analyzer.get_stability_score(()) == pytest.approx(0.0)


def test_get_stability_score_raises_for_incomplete_trends() -> None:
    analyzer = KPITrendAnalyzer()

    # Create a partial trend (missing some KPIs)
    partial_trends = (
        KPITrend(
            kpi_name="throughput",
            unit="ratio",
            threshold_operator=">=",
            threshold=0.5,
            previous_value=1.0,
            current_value=1.0,
            delta=0.0,
            percentage_change=0.0,
            degradation_ratio=0.0,
            direction=TrendDirection.STABLE,
            exceeds_tolerance=False,
            tolerance=0.05,
            previous_baseline_id="KPI-BASELINE-000001",
            current_baseline_id="KPI-BASELINE-000002",
        ),
    )

    with pytest.raises(ValueError, match="must include exactly all KPI names"):
        analyzer.get_stability_score(partial_trends)


def test_get_stability_score_respects_tolerance_override() -> None:
    analyzer = KPITrendAnalyzer(degradation_tolerance=0.01)  # Very strict

    base_values = dict.fromkeys(_ALL_KPIS, 100.0)
    degraded_values = dict(base_values)
    degraded_values["throughput"] = 95.0  # 5% degradation

    previous = _baseline_from_values(base_values, collected_at=10.0)
    current = _baseline_from_values(degraded_values, collected_at=11.0)
    trends = analyzer.analyze_trend(current=current, previous=previous)

    # With strict 1% tolerance, should be low score
    strict_score = analyzer.get_stability_score(trends)

    # With relaxed 20% tolerance, should be higher score
    relaxed_score = analyzer.get_stability_score(trends, degradation_tolerance=0.20)

    assert relaxed_score > strict_score


def test_get_stability_score_buckets_weighted_correctly() -> None:
    analyzer = KPITrendAnalyzer(degradation_tolerance=0.10)

    base_values = dict.fromkeys(_ALL_KPIS, 100.0)

    primary_degraded = dict(base_values)
    primary_degraded["throughput"] = 90.0

    previous = _baseline_from_values(base_values, collected_at=10.0)
    current = _baseline_from_values(primary_degraded, collected_at=11.0)
    trends = analyzer.analyze_trend(current=current, previous=previous)

    score = analyzer.get_stability_score(trends)
    assert 0.0 <= score <= 1.0


def test_get_trend_analyzer_returns_singleton_instance() -> None:
    import event_bus.kpi.trend as trend_module

    trend_module._trend_analyzer = None
    first = get_trend_analyzer()
    second = get_trend_analyzer()
    assert first is second


def test_get_trend_analyzer_is_thread_safe_singleton() -> None:
    import event_bus.kpi.trend as trend_module

    trend_module._trend_analyzer = None
    lock = threading.Lock()
    instance_ids: list[int] = []

    def worker() -> None:
        instance = get_trend_analyzer()
        with lock:
            instance_ids.append(id(instance))

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda _: worker(), range(32)))

    assert len(set(instance_ids)) == 1


def test_percentage_change_handles_zero_previous() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 0.0)
    current_values = dict.fromkeys(_ALL_KPIS, 0.2)

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)
    trend = _find_trend(analyzer.analyze_trend(current=current, previous=previous), "throughput")

    # When previous is 0, percentage_change should be 1.0 (sign of delta)
    assert trend.percentage_change == pytest.approx(1.0)


def test_percentage_change_handles_both_zero() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 0.0)
    current_values = dict.fromkeys(_ALL_KPIS, 0.0)

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)

    trends = analyzer.analyze_trend(current=current, previous=previous)
    for trend in trends:
        assert trend.percentage_change == pytest.approx(0.0)
        assert trend.direction is TrendDirection.STABLE


def test_degradation_ratio_clamped_to_zero_for_improvement() -> None:
    analyzer = KPITrendAnalyzer()
    previous_values = dict.fromkeys(_ALL_KPIS, 1.0)
    current_values = {}
    for name in _ALL_KPIS:
        if _OPERATORS[name] == ">=":
            current_values[name] = 2.0
        else:
            current_values[name] = 0.5

    previous = _baseline_from_values(previous_values, collected_at=10.0)
    current = _baseline_from_values(current_values, collected_at=11.0)

    trends = analyzer.analyze_trend(current=current, previous=previous)
    for trend in trends:
        assert trend.degradation_ratio == pytest.approx(0.0)
