from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from types import MappingProxyType
from typing import Any

import yaml
from event_bus.core.constants import CANONICAL_MESSAGE_TYPES

DEFAULT_CONTROL_PLANE_PATH = Path(".sisyphus/plans/phase3-control-plane.yaml")


class ControlPlaneLoadError(RuntimeError):
    pass


@dataclass(frozen=True)
class ControlPlaneConfig:
    version: str
    id_schemas: MappingProxyType[str, Any]
    message_types: tuple[str, ...]
    state_machines: MappingProxyType[str, Any]
    gates: MappingProxyType[str, Any]
    evidence_contract: MappingProxyType[str, Any]
    evidence_types: MappingProxyType[str, Any]
    raci: MappingProxyType[str, Any]
    kpi: MappingProxyType[str, Any]


_REQUIRED_SECTIONS: tuple[str, ...] = (
    "version",
    "id_schemas",
    "state_machines",
    "gates",
    "evidence_contract",
    "evidence_types",
    "raci",
    "kpi",
)
_CACHE_LOCK = Lock()
_CACHED_CONFIG: ControlPlaneConfig | None = None


def load_control_plane(path: str | Path) -> ControlPlaneConfig:
    resolved_path = Path(path)
    raw = _read_yaml_mapping(resolved_path)
    version = raw.get("version")

    if not isinstance(version, str) or not version:
        raise ControlPlaneLoadError("Control-plane key 'version' must be a non-empty string.")

    id_schemas = _freeze_mapping(
        _normalize_id_schemas(_resolve_section(raw, "id_schemas", "unified_ids"))
    )
    message_types = _normalize_message_types(raw)
    state_machines = _freeze_mapping(_resolve_section(raw, "state_machines"))
    gates = _freeze_mapping(_normalize_gates(_resolve_section(raw, "gates")))
    evidence_contract = _freeze_mapping(
        _resolve_section(raw, "evidence_contract", "evidence_contracts")
    )
    evidence_types = _freeze_mapping(_normalize_evidence_types(raw, evidence_contract))
    raci = _freeze_mapping(_resolve_section(raw, "raci"))
    kpi = _freeze_mapping(_resolve_section(raw, "kpi", "kpi_mapping"))

    _assert_required_sections(
        version=version,
        id_schemas=id_schemas,
        state_machines=state_machines,
        gates=gates,
        evidence_contract=evidence_contract,
        evidence_types=evidence_types,
        raci=raci,
        kpi=kpi,
    )

    return ControlPlaneConfig(
        version=version,
        id_schemas=id_schemas,
        message_types=message_types,
        state_machines=state_machines,
        gates=gates,
        evidence_contract=evidence_contract,
        evidence_types=evidence_types,
        raci=raci,
        kpi=kpi,
    )


def get_control_plane(path: str | Path | None = None) -> ControlPlaneConfig:
    global _CACHED_CONFIG
    load_path = DEFAULT_CONTROL_PLANE_PATH if path is None else Path(path)
    with _CACHE_LOCK:
        if _CACHED_CONFIG is None:
            _CACHED_CONFIG = load_control_plane(load_path)
        return _CACHED_CONFIG


def reload_control_plane(path: str | Path | None = None) -> ControlPlaneConfig:
    global _CACHED_CONFIG
    load_path = DEFAULT_CONTROL_PLANE_PATH if path is None else Path(path)
    with _CACHE_LOCK:
        _CACHED_CONFIG = load_control_plane(load_path)
        return _CACHED_CONFIG


def _read_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ControlPlaneLoadError(f"Control-plane file not found: {path}")
    try:
        with path.open("r", encoding="utf-8") as handle:
            loaded = yaml.safe_load(handle)
    except yaml.YAMLError as exc:
        raise ControlPlaneLoadError(f"Invalid YAML in control-plane file '{path}': {exc}") from exc
    except OSError as exc:
        raise ControlPlaneLoadError(f"Failed reading control-plane file '{path}': {exc}") from exc

    if not isinstance(loaded, dict):
        raise ControlPlaneLoadError("Control-plane YAML root must be a mapping.")
    return loaded


def _resolve_section(data: dict[str, Any], *keys: str) -> dict[str, Any] | list[Any]:
    for key in keys:
        section = data.get(key)
        if isinstance(section, (dict, list)):
            return section
    raise ControlPlaneLoadError(f"Missing required section: {keys[0]}")


def _normalize_id_schemas(raw: dict[str, Any] | list[Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ControlPlaneLoadError("Control-plane key 'id_schemas' must be a mapping.")

    normalized: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(value, str):
            normalized[key] = value
            continue
        if isinstance(value, dict) and isinstance(value.get("regex"), str):
            normalized[key] = value["regex"]
            continue
        raise ControlPlaneLoadError(
            f"Control-plane id schema '{key}' must be a regex string or include a 'regex' field."
        )
    return normalized


def _normalize_message_types(data: dict[str, Any]) -> tuple[str, ...]:
    raw = data.get("canonical_message_types", data.get("message_types"))
    if raw is None:
        return tuple(message_type.value for message_type in CANONICAL_MESSAGE_TYPES)
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        raise ControlPlaneLoadError(
            "Control-plane key 'canonical_message_types' must be a list of strings."
        )
    return tuple(raw)


def _normalize_gates(raw: dict[str, Any] | list[Any]) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if not isinstance(raw, list):
        raise ControlPlaneLoadError("Control-plane key 'gates' must be a mapping or list.")

    normalized: dict[str, Any] = {}
    for gate in raw:
        if not isinstance(gate, dict):
            raise ControlPlaneLoadError("Each gate entry must be a mapping.")
        gate_id = gate.get("id")
        if not isinstance(gate_id, str) or not gate_id:
            raise ControlPlaneLoadError("Each gate entry must have a non-empty string 'id'.")
        normalized[gate_id] = gate
    return normalized


def _normalize_evidence_types(
    data: dict[str, Any], evidence_contract: MappingProxyType[str, Any]
) -> dict[str, Any]:
    top_level = data.get("evidence_types")
    if isinstance(top_level, dict):
        return top_level
    nested_catalog = evidence_contract.get("evidence_catalog")
    if isinstance(nested_catalog, MappingProxyType):
        return dict(nested_catalog)
    raise ControlPlaneLoadError("Missing required section: evidence_types")


def _assert_required_sections(**sections: Any) -> None:
    for key in _REQUIRED_SECTIONS:
        if key not in sections or sections[key] in (None, (), {}):
            raise ControlPlaneLoadError(f"Missing required section: {key}")


def _freeze_mapping(raw: dict[str, Any] | list[Any]) -> MappingProxyType[str, Any]:
    if not isinstance(raw, dict):
        raise ControlPlaneLoadError("Expected mapping data for immutable section conversion.")
    frozen: dict[str, Any] = {}
    for key, value in raw.items():
        frozen[str(key)] = _deep_freeze(value)
    return MappingProxyType(frozen)


def _deep_freeze(value: Any) -> Any:
    if isinstance(value, dict):
        return MappingProxyType({str(k): _deep_freeze(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(_deep_freeze(item) for item in value)
    return value


__all__ = [
    "ControlPlaneConfig",
    "ControlPlaneLoadError",
    "DEFAULT_CONTROL_PLANE_PATH",
    "get_control_plane",
    "load_control_plane",
    "reload_control_plane",
]
