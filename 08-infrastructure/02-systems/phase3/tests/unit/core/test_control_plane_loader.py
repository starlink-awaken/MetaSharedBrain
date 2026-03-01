from __future__ import annotations

from pathlib import Path
from threading import Thread
from types import MappingProxyType
from typing import Any

import event_bus.core.control_plane_loader as loader
import pytest
import yaml
from event_bus.core.constants import CANONICAL_MESSAGE_TYPES
from event_bus.core.control_plane_loader import (
    ControlPlaneConfig,
    ControlPlaneLoadError,
    get_control_plane,
    load_control_plane,
    reload_control_plane,
)


@pytest.fixture(autouse=True)
def reset_loader_cache() -> None:
    loader._CACHED_CONFIG = None


@pytest.fixture
def valid_control_plane_data() -> dict[str, Any]:
    return {
        "version": "1.0.0",
        "id_schemas": {
            "intent_id": "^INT-[0-9]{8}-[0-9]{3,}$",
            "task_id": "^TASK-[0-9]{8}-[0-9]{3,}$",
            "squad_id": "^SQD-[a-f0-9]{6,16}-[0-9]{3,}$",
            "gate_id": "^G[0-4]-[a-z0-9_]+-[0-9]{3,}$",
            "event_id": "^EVT-[0-9]{8}-[0-9]{3,}$",
            "capability_id": "^CAP-(L-2|L-1|L0|L1|L2|L3|L4)-[a-z0-9_]+-[0-9]{3,}$",
            "kpi_id": "^KPI-(primary|secondary|tertiary)-[a-z0-9_]+$",
        },
        "canonical_message_types": [
            "TASK_COMPLETED",
            "TASK_ASSIGNED",
            "TASK_BLOCKED",
        ],
        "state_machines": {
            "task_states": {
                "states": ["draft", "completed"],
                "initial_state": "draft",
                "terminal_states": ["completed"],
                "transitions": [{"from": "draft", "to": "completed"}],
            }
        },
        "gates": {
            "G0": {
                "timeout_seconds": 300,
                "evidence_required": ["constitutional_alignment"],
            }
        },
        "evidence_contract": {
            "required_fields": ["source", "owner"],
            "validation": {"missing_field_behavior": "reject_evidence"},
        },
        "evidence_types": {
            "constitutional_alignment": {
                "quality_threshold": 0.8,
                "ttl_seconds": 3600,
                "owner": "governor",
            }
        },
        "raci": {"roles": {"board": {"layer": "L2"}}},
        "kpi": {
            "primary": {
                "kpi_id": "KPI-primary-prime_satisfaction",
                "metrics": [{"metric": "task_completion_rate", "threshold": 0.9}],
            }
        },
    }


def _write_yaml(tmp_path: Path, payload: dict[str, Any], name: str = "control-plane.yaml") -> Path:
    target = tmp_path / name
    target.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return target


def test_load_control_plane_with_valid_yaml_returns_config(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    path = _write_yaml(tmp_path, valid_control_plane_data)
    config = load_control_plane(path)

    assert isinstance(config, ControlPlaneConfig)
    assert config.version == "1.0.0"


def test_control_plane_top_level_types_are_immutable(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    config = load_control_plane(_write_yaml(tmp_path, valid_control_plane_data))

    assert isinstance(config.id_schemas, MappingProxyType)
    assert isinstance(config.state_machines, MappingProxyType)
    assert isinstance(config.gates, MappingProxyType)
    assert isinstance(config.evidence_contract, MappingProxyType)
    assert isinstance(config.evidence_types, MappingProxyType)
    assert isinstance(config.raci, MappingProxyType)
    assert isinstance(config.kpi, MappingProxyType)
    assert isinstance(config.message_types, tuple)


def test_id_schemas_extract_regex_when_entries_are_mappings(tmp_path: Path) -> None:
    data = {
        "version": "1.0.0",
        "id_schemas": {"intent_id": {"regex": "^INT-[0-9]{8}-[0-9]{3,}$"}},
        "canonical_message_types": ["TASK_COMPLETED"],
        "state_machines": {"task_states": {}},
        "gates": {"G0": {}},
        "evidence_contract": {"required_fields": ["source"]},
        "evidence_types": {
            "constitutional_alignment": {"ttl_seconds": 1, "quality_threshold": 0.8}
        },
        "raci": {"roles": {}},
        "kpi": {"primary": {}},
    }

    config = load_control_plane(_write_yaml(tmp_path, data))
    assert config.id_schemas["intent_id"] == "^INT-[0-9]{8}-[0-9]{3,}$"


def test_nested_dicts_are_mapping_proxy(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    config = load_control_plane(_write_yaml(tmp_path, valid_control_plane_data))

    nested = config.state_machines["task_states"]
    assert isinstance(nested, MappingProxyType)
    with pytest.raises(TypeError):
        nested["initial_state"] = "blocked"  # type: ignore[index]


def test_lists_are_frozen_to_tuples(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    config = load_control_plane(_write_yaml(tmp_path, valid_control_plane_data))

    states = config.state_machines["task_states"]["states"]
    assert isinstance(states, tuple)


def test_mapping_proxy_blocks_top_level_mutation(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    config = load_control_plane(_write_yaml(tmp_path, valid_control_plane_data))

    with pytest.raises(TypeError):
        config.id_schemas["new"] = "^X$"  # type: ignore[index]


def test_load_control_plane_raises_for_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ControlPlaneLoadError, match="file not found"):
        load_control_plane(tmp_path / "missing.yaml")


def test_load_control_plane_raises_for_invalid_yaml(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.yaml"
    invalid.write_text("version: [unterminated", encoding="utf-8")

    with pytest.raises(ControlPlaneLoadError, match="Invalid YAML"):
        load_control_plane(invalid)


def test_load_control_plane_raises_when_required_section_missing(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    payload = valid_control_plane_data.copy()
    payload.pop("raci")

    with pytest.raises(ControlPlaneLoadError, match="Missing required section: raci"):
        load_control_plane(_write_yaml(tmp_path, payload))


def test_load_control_plane_raises_for_non_mapping_root(tmp_path: Path) -> None:
    path = tmp_path / "root-list.yaml"
    path.write_text("- just\n- a-list\n", encoding="utf-8")

    with pytest.raises(ControlPlaneLoadError, match="root must be a mapping"):
        load_control_plane(path)


def test_get_control_plane_returns_same_cached_instance(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    path = _write_yaml(tmp_path, valid_control_plane_data)

    first = get_control_plane(path)
    second = get_control_plane(path)

    assert first is second


def test_reload_control_plane_replaces_cached_instance(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    first_path = _write_yaml(tmp_path, valid_control_plane_data, name="a.yaml")
    first = get_control_plane(first_path)

    updated = valid_control_plane_data.copy()
    updated["version"] = "2.0.0"
    second = reload_control_plane(_write_yaml(tmp_path, updated, name="b.yaml"))

    assert first is not second
    assert second.version == "2.0.0"
    assert get_control_plane(first_path) is second


def test_get_control_plane_uses_default_path_when_no_arg(
    tmp_path: Path, valid_control_plane_data: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _write_yaml(tmp_path, valid_control_plane_data)
    monkeypatch.setattr(loader, "DEFAULT_CONTROL_PLANE_PATH", path)

    config = get_control_plane()
    assert config.version == "1.0.0"


def test_get_control_plane_is_thread_safe(
    tmp_path: Path, valid_control_plane_data: dict[str, Any]
) -> None:
    path = _write_yaml(tmp_path, valid_control_plane_data)
    results: list[ControlPlaneConfig] = []

    def target() -> None:
        results.append(get_control_plane(path))

    threads = [Thread(target=target) for _ in range(12)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == 12
    first = results[0]
    assert all(item is first for item in results)


def test_alias_sections_from_ssot_shape_are_supported(tmp_path: Path) -> None:
    payload = {
        "version": "1.0.0",
        "unified_ids": {"intent_id": {"regex": "^INT-[0-9]{8}-[0-9]{3,}$"}},
        "state_machines": {"task_states": {}},
        "gates": [{"id": "G0", "timeout_seconds": 300}],
        "evidence_contracts": {
            "required_fields": ["source"],
            "evidence_catalog": {
                "constitutional_alignment": {"ttl_seconds": 3600, "quality_threshold": 0.8}
            },
        },
        "raci": {"roles": {}},
        "kpi_mapping": {"primary": {}},
    }

    config = load_control_plane(_write_yaml(tmp_path, payload))

    assert config.id_schemas["intent_id"].startswith("^INT-")
    assert "G0" in config.gates
    assert "constitutional_alignment" in config.evidence_types


def test_message_types_fall_back_to_constants_when_missing(tmp_path: Path) -> None:
    payload = {
        "version": "1.0.0",
        "id_schemas": {"intent_id": "^INT-[0-9]{8}-[0-9]{3,}$"},
        "state_machines": {"task_states": {}},
        "gates": {"G0": {}},
        "evidence_contract": {"required_fields": ["source"]},
        "evidence_types": {
            "constitutional_alignment": {"ttl_seconds": 1, "quality_threshold": 0.8}
        },
        "raci": {"roles": {}},
        "kpi": {"primary": {}},
    }

    config = load_control_plane(_write_yaml(tmp_path, payload))
    expected = tuple(message_type.value for message_type in CANONICAL_MESSAGE_TYPES)
    assert config.message_types == expected


def test_load_control_plane_rejects_invalid_message_types_type(tmp_path: Path) -> None:
    payload = {
        "version": "1.0.0",
        "id_schemas": {"intent_id": "^INT-[0-9]{8}-[0-9]{3,}$"},
        "canonical_message_types": "TASK_COMPLETED",
        "state_machines": {"task_states": {}},
        "gates": {"G0": {}},
        "evidence_contract": {"required_fields": ["source"]},
        "evidence_types": {
            "constitutional_alignment": {"ttl_seconds": 1, "quality_threshold": 0.8}
        },
        "raci": {"roles": {}},
        "kpi": {"primary": {}},
    }

    with pytest.raises(ControlPlaneLoadError, match="canonical_message_types"):
        load_control_plane(_write_yaml(tmp_path, payload))
