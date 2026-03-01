"""
🛡️ ImmuneSubscriber (Ring 4) — 免疫系统订阅者
每隔 N 个脉冲扫描 L0 审计日志，检测近期违规并发布免疫告警。
实现 RFC-032 Phase 1: Visual Gravity v2 — Immune Response。
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ImmuneSubscriber:
    """Ring-4 subscriber: scans L0 audit DB every 6 pulses and emits threat overlays."""

    SCAN_INTERVAL = 6  # every 6 pulses ≈ 30 minutes

    def __init__(self, event_bus: Any, root_dir: Path) -> None:
        self.bus = event_bus
        self.root_dir = Path(root_dir)
        self.pulse_count = 0
        self.bus.subscribe("immune_service", self.on_pulse)

    # ── event handler ──────────────────────────────────────────────────────────

    def on_pulse(self, event: Any) -> None:
        if event.intent != "system_pulse":
            return

        self.pulse_count += 1

        if self.pulse_count % self.SCAN_INTERVAL == 0:
            self._scan_violations()

    # ── core scan ──────────────────────────────────────────────────────────────

    def _scan_violations(self) -> None:
        db_path = self.root_dir / "l0_audit.db"

        if not db_path.exists():
            print(f"⚠️  [Immune] l0_audit.db not found at {db_path}. Skipping scan.")
            return

        recent_violations: list[dict] = []
        recent_anomalies: list[dict] = []

        try:
            conn = sqlite3.connect(str(db_path))
            conn.row_factory = sqlite3.Row
            try:
                cur = conn.execute(
                    """
                    SELECT rule_id, file_path, severity, created_at
                    FROM violations
                    WHERE created_at > datetime('now', '-24 hours')
                    ORDER BY created_at DESC
                    LIMIT 20
                    """
                )
                recent_violations = [dict(row) for row in cur.fetchall()]

                cur = conn.execute(
                    """
                    SELECT event_type, details, timestamp
                    FROM audit_events
                    WHERE timestamp > datetime('now', '-24 hours')
                    ORDER BY timestamp DESC
                    LIMIT 10
                    """
                )
                recent_anomalies = [dict(row) for row in cur.fetchall()]
            finally:
                conn.close()

        except sqlite3.Error as exc:
            print(f"⚠️  [Immune] DB read error: {exc}. Skipping scan.")
            return

        violation_count = len(recent_violations)
        anomaly_count = len(recent_anomalies)
        threat_level = self._compute_threat_level(violation_count)

        overlay = {
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
            "pulse_id": self.pulse_count,
            "threat_level": threat_level,
            "violations_24h": violation_count,
            "anomalies_24h": anomaly_count,
            "recent_violations": recent_violations,
            "recent_anomalies": recent_anomalies,
        }

        self._write_overlay(overlay)
        self._publish_alert(threat_level)

        print(
            f"🛡️ [Immune] Pulse {self.pulse_count}. "
            f"Threat: {threat_level}. "
            f"Violations(24h): {violation_count}"
        )

    # ── helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _compute_threat_level(violation_count: int) -> str:
        if violation_count == 0:
            return "CLEAN"
        if violation_count <= 5:
            return "WARN"
        return "CRITICAL"

    def _write_overlay(self, overlay: dict) -> None:
        overlay_path = self.root_dir / "07-memory" / "08-cache" / "threat_overlay.json"
        overlay_path.parent.mkdir(parents=True, exist_ok=True)
        overlay_path.write_text(json.dumps(overlay, ensure_ascii=False, indent=2))

    def _publish_alert(self, threat_level: str) -> None:
        self.bus.publish(
            {
                "sender": "immune_service",
                "receiver": "all",
                "intent": "immune_alert",
                "payload": {
                    "threat_level": threat_level,
                    "pulse_id": self.pulse_count,
                },
            }
        )
