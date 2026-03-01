"""
🌙 DreamingSubscriber (Ring 5) — 潜意识梦境订阅者
在低活跃期（每 N 个脉冲）自动整合知识：扫描孤立记忆、
过期基因片段、未缓存的高频向量。
实现 RFC-033 Phase 1: Subconscious Dreaming。
"""

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


class DreamingSubscriber:
    def __init__(self, event_bus: Any, root_dir: Path, memory: Any = None):
        self.bus = event_bus
        self.root_dir = root_dir
        self.memory = memory
        self.pulse_count = 0
        self.dream_interval = 4  # every 4 pulses ~20 min
        self.bus.subscribe("dreaming_service", self.on_pulse)

    def on_pulse(self, event: Any):
        if event.intent != "system_pulse":
            return

        self.pulse_count += 1

        if self.pulse_count % self.dream_interval == 0:
            self._dream_cycle(self.pulse_count)

    def _dream_cycle(self, pulse_id: int):
        try:
            print(f"🌙 [Dream] Entering subconscious cycle #{pulse_id}...")

            all_findings = []
            all_findings.extend(self._scan_stale_genes())
            all_findings.extend(self._scan_orphan_memory())
            all_findings.extend(self._scan_dream_opportunities())

            dream_report = {
                "dream_id": pulse_id,
                "timestamp": datetime.now().isoformat(),
                "total_findings": len(all_findings),
                "findings": all_findings,
            }

            # Write report to disk
            report_dir = self.root_dir / "07-memory" / "09-audit" / "dream_reports"
            report_dir.mkdir(parents=True, exist_ok=True)
            report_path = report_dir / f"dream-{pulse_id:04d}.json"
            report_path.write_text(json.dumps(dream_report, ensure_ascii=False, indent=2))

            # Publish insights to evolution_service
            self.bus.publish({
                "sender": "dreaming_service",
                "receiver": "evolution_service",
                "intent": "dream_insights",
                "payload": dream_report,
            })

            print(f"✅ [Dream] Cycle complete. {len(all_findings)} insights → evolution_service")

        except Exception as e:
            print(f"⚠️ [Dream] Dream cycle #{pulse_id} failed: {e}")

    # ─────────────────────────────────────────────
    # Sub-scan A: stale gene/residual files in cortex
    # ─────────────────────────────────────────────
    def _scan_stale_genes(self) -> list:
        findings = []
        try:
            cortex_dir = self.root_dir / "08-infrastructure" / "02-systems" / "cortex"
            if not cortex_dir.exists():
                return findings

            cutoff = datetime.now() - timedelta(days=7)
            count = 0
            for py_file in cortex_dir.rglob("*.py"):
                if count >= 5:
                    break
                name = py_file.name.lower()
                if "gene" not in name and "residual" not in name:
                    continue
                mtime = datetime.fromtimestamp(py_file.stat().st_mtime)
                if mtime < cutoff:
                    age_days = (datetime.now() - mtime).days
                    findings.append({
                        "type": "stale_gene",
                        "file": str(py_file.relative_to(self.root_dir)),
                        "age_days": age_days,
                        "action": "consider_archiving",
                    })
                    count += 1
        except Exception as e:
            print(f"⚠️ [Dream] _scan_stale_genes error: {e}")
        return findings

    # ─────────────────────────────────────────────
    # Sub-scan B: orphan RFCs with no tasks
    # ─────────────────────────────────────────────
    def _scan_orphan_memory(self) -> list:
        findings = []
        db_path = self.root_dir / "HIVE_CORE.db"
        try:
            if not db_path.exists():
                return findings
            conn = sqlite3.connect(str(db_path))
            try:
                cursor = conn.execute(
                    """
                    SELECT id, title FROM rfcs r
                    WHERE r.status = 'IMPLEMENTED'
                      AND NOT EXISTS (
                          SELECT 1 FROM tasks t WHERE t.rfc_id = r.id
                      )
                    LIMIT 5
                    """
                )
                for row in cursor.fetchall():
                    findings.append({
                        "type": "orphan_rfc",
                        "id": row[0],
                        "title": row[1],
                        "action": "consider_adding_tasks_or_archiving",
                    })
            finally:
                conn.close()
        except Exception as e:
            print(f"⚠️ [Dream] _scan_orphan_memory error: {e}")
        return findings

    # ─────────────────────────────────────────────
    # Sub-scan C: cache / audit bloat opportunities
    # ─────────────────────────────────────────────
    def _scan_dream_opportunities(self) -> list:
        findings = []
        try:
            # Check cache bloat (files older than 1 day)
            cache_dir = self.root_dir / "07-memory" / "08-cache"
            if cache_dir.exists():
                cutoff = datetime.now() - timedelta(days=1)
                old_files = [
                    f for f in cache_dir.rglob("*")
                    if f.is_file() and datetime.fromtimestamp(f.stat().st_mtime) < cutoff
                ]
                if len(old_files) > 10:
                    findings.append({
                        "type": "cache_bloat",
                        "count": len(old_files),
                        "action": "consider_cleanup",
                    })

            # Check audit log volume
            audit_dir = self.root_dir / "07-memory" / "09-audit"
            if audit_dir.exists():
                audit_files = [f for f in audit_dir.rglob("*") if f.is_file()]
                if len(audit_files) > 100:
                    findings.append({
                        "type": "audit_bloat",
                        "count": len(audit_files),
                        "action": "consider_cleanup",
                    })
        except Exception as e:
            print(f"⚠️ [Dream] _scan_dream_opportunities error: {e}")
        return findings
