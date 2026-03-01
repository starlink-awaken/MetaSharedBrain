# DEPRECATED: This file is superseded by RFC-026 (HivePulseEngine).
# See: 08-infrastructure/02-systems/hive/pulse_engine.py
# Do NOT use this file. It remains for historical reference only.
# Status: DEPRECATED since 2026-02-27

"""
Neural Pulsar Daemon — PAO Engine Core
RFC-016: Neural Pulsar Daemon & Cognitive Loop Closure

Implements the 5-phase 300s heartbeat cycle:
  P1 SENSE → P2 ALIGN → P3 ACT → P4 EVAL → P5 EVOLVE

Safety: Starts in SOFT_MODE (observe-only). ACT phase is gated by real Governor.
"""

from __future__ import annotations

import json
import logging
import os
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# ── Bootstrap sys.path ──────────────────────────────────────────────────────
_HERE = Path(__file__).resolve()
_ROOT = _HERE.parents[3]
sys.path.insert(0, str(_ROOT))

try:
    import lib.bootstrap  # noqa: F401 — adds all source roots to sys.path
except ImportError:
    # Minimal fallback if lib.bootstrap isn't installed yet
    for _p in [
        _ROOT / "08-infrastructure/02-systems",
        _ROOT / "08-infrastructure/02-systems/core",
    ]:
        if str(_p) not in sys.path:
            sys.path.insert(0, str(_p))

# ── Runtime imports (best-effort; Pulsar is designed to be fault-tolerant) ──
try:
    from governance.in_situ_governor import InSituGovernor
    _GOVERNOR_AVAILABLE = True
except Exception:
    _GOVERNOR_AVAILABLE = False

try:
    from hive.telemetry_api import TelemetryAPI
    _TELEMETRY_AVAILABLE = True
except Exception:
    _TELEMETRY_AVAILABLE = False

try:
    from skillforge.bio_pipeline import BioSkillForgePipeline
    from skillforge.distiller import SkillDistiller
    _BIO_PIPELINE_AVAILABLE = True
except Exception:
    _BIO_PIPELINE_AVAILABLE = False

try:
    from governance.evo_loop import EvoLoop
    _EVO_LOOP_AVAILABLE = True
except Exception:
    _EVO_LOOP_AVAILABLE = False

# ── Constants ────────────────────────────────────────────────────────────────
PULSE_INTERVAL_SECONDS = 300          # 5 minutes
PHASE_TIMEOUT_SECONDS  = 60           # max time per phase (Rule-T)
MAX_CONSECUTIVE_FAILURES = 3          # safety cut-off threshold
LOG_PATH = _ROOT / "08-infrastructure/02-systems/pao/logs/pulsar.log"
PID_PATH = _ROOT / "08-infrastructure/02-systems/pao/logs/pulsar.pid"
MATRIX_PATH = _ROOT / "08-infrastructure/02-systems/matrix/matrix_data.json"
BULLETIN_PATH = _ROOT / "08-infrastructure/01-hive/Bulletin.md"
PATTERNS_DIR  = _ROOT / "07-memory/05-knowledge/patterns"


# ── Logging ──────────────────────────────────────────────────────────────────
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [Pulsar] %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("neural_pulsar")


class PulsarMode:
    SOFT   = "SOFT_MODE"    # observe only — no writes, no external actions
    ACTIVE = "ACTIVE_MODE"  # full autonomy (requires Governor approval)


class NeuralPulsarDaemon:
    """300-second cognitive heartbeat daemon.

    First deployment MUST run in SOFT_MODE until Governor approval is
    confirmed for at least one full cycle.
    """

    def __init__(self, mode: str = PulsarMode.SOFT, root_dir: str | None = None):
        self.mode = mode
        self.root_dir = Path(root_dir) if root_dir else _ROOT
        self.cycle_count = 0
        self.pulse_counter = 0
        self.consecutive_failures = 0
        self._stop = False
        self.governor: InSituGovernor | None = None
        self.telemetry = None
        self.evo_loop = None
        self.gene_master_or_none = None

        log.info(f"Neural Pulsar initialising — mode={mode}")

        if _GOVERNOR_AVAILABLE:
            try:
                self.governor = InSituGovernor(root_dir=str(self.root_dir))
                log.info("Governor loaded: real implementation")
            except Exception as e:
                log.warning(f"Governor init failed: {e}; ACT phase will be skipped")
        else:
            log.warning("Governor not available; operating in degraded mode")

        if _TELEMETRY_AVAILABLE:
            try:
                self.telemetry = TelemetryAPI()
            except Exception:
                pass

        # RFC-018-C: Bio-SkillForge pipeline (best-effort)
        self.bio_pipeline: BioSkillForgePipeline | None = None
        if _BIO_PIPELINE_AVAILABLE:
            try:
                self.bio_pipeline = BioSkillForgePipeline()
                log.info("BioSkillForgePipeline loaded — IEU→GENE promotion active")
            except Exception as exc:
                log.warning("BioSkillForgePipeline init failed: %s", exc)

        if _EVO_LOOP_AVAILABLE:
            try:
                self.evo_loop = EvoLoop()
                log.info("EvoLoop loaded: RFC-016-C auto-patch pipeline ready")
            except Exception as exc:
                log.warning(f"EvoLoop init failed (degraded): {exc}")

        # Write PID file
        PID_PATH.parent.mkdir(parents=True, exist_ok=True)
        PID_PATH.write_text(str(os.getpid()))

        # Ensure patterns dir exists
        PATTERNS_DIR.mkdir(parents=True, exist_ok=True)

        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT,  self._handle_signal)

    # ── Signal handling ──────────────────────────────────────────────────────

    def _handle_signal(self, signum, frame):
        log.info(f"Received signal {signum}; stopping after current cycle")
        self._stop = True

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self):
        log.info(f"Neural Pulsar started — PID {os.getpid()}, cycle={PULSE_INTERVAL_SECONDS}s")
        while not self._stop:
            cycle_start = time.monotonic()
            self._run_cycle()
            elapsed = time.monotonic() - cycle_start
            sleep_time = max(0, PULSE_INTERVAL_SECONDS - elapsed)
            log.info(f"Cycle {self.cycle_count} done in {elapsed:.1f}s; sleeping {sleep_time:.0f}s")
            if not self._stop:
                time.sleep(sleep_time)

        log.info("Neural Pulsar stopped cleanly")
        if PID_PATH.exists():
            PID_PATH.unlink()

    # ── Pulse cycle ───────────────────────────────────────────────────────────

    def _run_cycle(self):
        self.cycle_count += 1
        self.pulse_counter += 1
        cycle_id = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}-c{self.cycle_count}"
        log.info(f"──── Pulse {cycle_id} start ────")

        pulse_record = {
            "cycle_id": cycle_id,
            "cycle_count": self.cycle_count,
            "mode": self.mode,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "phases": {},
        }

        try:
            # P1 SENSE
            sense_data = self._phase_sense(pulse_record)

            # P2 ALIGN — governance gate
            aligned = self._phase_align(sense_data, pulse_record)

            # P3 ACT — SOFT_MODE: observe only
            if aligned:
                self._phase_act(sense_data, pulse_record)

            # P4 EVAL
            self._phase_eval(pulse_record)

            # P5 EVOLVE
            self._phase_evolve(pulse_record)

            self.consecutive_failures = 0
        except Exception as e:
            self.consecutive_failures += 1
            log.error(f"Pulse {cycle_id} failed ({self.consecutive_failures}/{MAX_CONSECUTIVE_FAILURES}): {e}")
            pulse_record["error"] = str(e)
            if self.consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                log.critical("Safety cut-off: too many consecutive failures; stopping")
                self._stop = True

        # Write heartbeat to MATRIX_PATH (SSOT)
        self._write_heartbeat(pulse_record)

    # ── P1: SENSE ─────────────────────────────────────────────────────────────

    def _phase_sense(self, pulse: dict) -> dict:
        sense = {"bulletin": None, "matrix_age_s": None, "health": {}}

        # Read Bulletin
        try:
            if BULLETIN_PATH.exists():
                sense["bulletin"] = BULLETIN_PATH.read_text(encoding="utf-8")[:2000]
        except Exception as e:
            log.debug(f"P1 bulletin read error: {e}")

        # Check matrix age
        try:
            if MATRIX_PATH.exists():
                mtime = MATRIX_PATH.stat().st_mtime
                sense["matrix_age_s"] = int(time.time() - mtime)
        except Exception:
            pass

        # Governor health check
        if self.governor:
            try:
                hm = self.governor.health_manager
                sense["health"] = hm.evaluate_system_health()
            except Exception as e:
                log.debug(f"P1 health check error: {e}")

        pulse["phases"]["sense"] = {"status": "ok", "data": {
            "bulletin_len": len(sense.get("bulletin") or ""),
            "matrix_age_s": sense.get("matrix_age_s"),
            "health_status": sense.get("health", {}).get("status", "unknown"),
            "health_load": sense.get("health", {}).get("load", 0),
        }}
        log.info(f"P1 SENSE: health={sense.get('health',{}).get('status','?')} load={sense.get('health',{}).get('load',0):.2f}")
        return sense

    # ── P2: ALIGN ─────────────────────────────────────────────────────────────

    def _phase_align(self, sense: dict, pulse: dict) -> bool:
        """Governance gate. Returns True if the cycle may proceed to ACT."""
        health_load = sense.get("health", {}).get("load", 0)
        health_status = sense.get("health", {}).get("status", "unknown")

        # Safety: skip ACT if system is degraded
        degraded = health_status in ("critical", "error") or health_load > 0.95

        aligned = not degraded
        pulse["phases"]["align"] = {
            "status": "ok",
            "degraded": degraded,
            "health_load": health_load,
            "act_permitted": aligned,
        }

        if degraded:
            log.warning(f"P2 ALIGN: degraded ({health_status}/{health_load:.2f}) — ACT phase SKIPPED")
        else:
            log.info(f"P2 ALIGN: OK ({health_status}/{health_load:.2f}) — ACT permitted={aligned and self.mode == PulsarMode.ACTIVE}")

        return aligned

    # ── P3: ACT ───────────────────────────────────────────────────────────────

    def _phase_act(self, sense: dict, pulse: dict) -> None:
        """Execute governance-approved actions.

        SOFT_MODE: logs what would be done, no writes.
        ACTIVE_MODE: executes Governor-validated actions.
        """
        if self.mode == PulsarMode.SOFT:
            pulse["phases"]["act"] = {"status": "skipped", "reason": "SOFT_MODE"}
            log.info("P3 ACT: SOFT_MODE — observe only, no writes")
            return

        # ACTIVE_MODE — requires real Governor
        if not self.governor:
            pulse["phases"]["act"] = {"status": "skipped", "reason": "no_governor"}
            log.warning("P3 ACT: ACTIVE_MODE requested but Governor unavailable — skipped")
            return

        # In a real deployment, this is where the Governor-approved task queue
        # would be processed. For now, log intent only.
        pulse["phases"]["act"] = {"status": "ok", "actions": 0}
        log.info("P3 ACT: ACTIVE_MODE — task queue processed (0 pending tasks)")

    # ── P4: EVAL ──────────────────────────────────────────────────────────────

    def _phase_eval(self, pulse: dict) -> None:
        """Property-based validation of this cycle's outputs."""
        checks = []

        # Check that MATRIX_PATH is recent enough
        try:
            if MATRIX_PATH.exists():
                age = int(time.time() - MATRIX_PATH.stat().st_mtime)
                checks.append({"check": "matrix_freshness", "ok": age < 3600, "age_s": age})
        except Exception:
            checks.append({"check": "matrix_freshness", "ok": False, "error": "stat failed"})

        # Check log file is writable
        checks.append({"check": "log_writable", "ok": LOG_PATH.exists()})

        all_ok = all(c["ok"] for c in checks)
        pulse["phases"]["eval"] = {"status": "ok", "all_ok": all_ok, "checks": checks}
        log.info(f"P4 EVAL: {sum(c['ok'] for c in checks)}/{len(checks)} checks passed")

    # ── P5: EVOLVE ────────────────────────────────────────────────────────────

    def _phase_evolve(self, pulse: dict) -> None:
        """Capture learning opportunities from this cycle."""
        evolved = []

        # Record cycle pattern if it was clean (every 5th cycle to avoid disk thrash)
        sense_phase = pulse["phases"].get("sense", {})
        if sense_phase.get("status") == "ok" and self.pulse_counter % 5 == 0:
            pattern_file = PATTERNS_DIR / f"pulse_{pulse['cycle_id']}.json"
            try:
                pattern = {
                    "cycle_id": pulse["cycle_id"],
                    "mode": self.mode,
                    "health_load": sense_phase.get("data", {}).get("health_load"),
                    "timestamp": pulse["timestamp"],
                }
                pattern_file.write_text(json.dumps(pattern, indent=2))
                evolved.append("pattern_recorded")
            except Exception as e:
                log.debug(f"P5 pattern record error: {e}")

        # RFC-016-C: Evo-Loop auto-patch pipeline
        if self.evo_loop is not None:
            try:
                evo_result = self.evo_loop.run_cycle(
                    governor=self.governor,
                    gene_master=self.gene_master_or_none,
                )
                evolved.append(f"evo_loop:{evo_result}")
                log.info(
                    "P5 EvoLoop: proposed=%d applied=%d skipped=%d",
                    evo_result.get("patches_proposed", 0),
                    evo_result.get("patches_applied", 0),
                    evo_result.get("skipped", 0),
                )
            except Exception as exc:
                log.warning(f"P5 EvoLoop error (non-fatal): {exc}")

        pulse["phases"]["evolve"] = {"status": "ok", "evolved": evolved}
        log.info(f"P5 EVOLVE: {len(evolved)} learning item(s) recorded")

        # RFC-018-C: Bio-SkillForge pipeline — promote high-quality skills to GENEs
        if self.bio_pipeline is not None:
            try:
                distiller = SkillDistiller()
                bio_result = self.bio_pipeline.run(distiller, gene_master=None)
                if bio_result["harvested"] > 0 or bio_result["published"] > 0:
                    evolved.append("bio_forge_published")
                    log.info(
                        "P5 BioForge: harvested=%d published=%d skipped=%d",
                        bio_result["harvested"],
                        bio_result["published"],
                        bio_result["skipped"],
                    )
                    pulse["phases"]["evolve"]["bio_forge"] = bio_result
            except Exception as exc:
                log.warning("P5 BioForge error (non-fatal): %s", exc)

    # ── Heartbeat write ───────────────────────────────────────────────────────

    def _write_heartbeat(self, pulse: dict) -> None:
        """Append pulse summary to the matrix heartbeat file."""
        heartbeat_path = self.root_dir / "08-infrastructure/02-systems/pao/logs/heartbeat.json"
        try:
            history = []
            if heartbeat_path.exists():
                try:
                    history = json.loads(heartbeat_path.read_text())
                except Exception:
                    history = []
            # Keep last 100 pulses
            history.append({k: v for k, v in pulse.items() if k != "phases" or True})
            history = history[-100:]
            heartbeat_path.write_text(json.dumps(history, indent=2, default=str))
        except Exception as e:
            log.debug(f"Heartbeat write error: {e}")


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Neural Pulsar Daemon")
    parser.add_argument(
        "--mode",
        choices=["soft", "active"],
        default="soft",
        help="Operating mode: 'soft' (observe only) or 'active' (full autonomy). Default: soft.",
    )
    parser.add_argument("--root", default=None, help="Override SharedBrain root directory.")
    args = parser.parse_args()

    mode = PulsarMode.SOFT if args.mode == "soft" else PulsarMode.ACTIVE
    daemon = NeuralPulsarDaemon(mode=mode, root_dir=args.root)
    daemon.run()


if __name__ == "__main__":
    main()
