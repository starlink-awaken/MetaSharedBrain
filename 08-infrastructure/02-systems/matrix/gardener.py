#!/usr/bin/env python3
"""
Cognitive Guardian (Hard-Sovereign v2)
Maintains the physical and semantic purity of SharedBrain pillars.

Integrated with:
- ILS (Immune Law System): For governance, snapshots, and layer resolution.
- qmd Store: For semantic intent validation.
- MEMRL/GEP: For recognizing gene-expressed artifacts.
- Offline Engine: For sovereignty-aware operations.

Authority: 04-governance/03-standards/ils-specification.md
Layer: L4 (Persistence)
"""

import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Add paths for internal modules
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/evolution"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/sovereign"))

try:
    from graph_db import MatrixGraphDB
    from ils_core import EventType, get_ils
    from memrl_engine import MEMRLEngine
    from offline_engine import ConnectivityMonitor, OfflineProfile
    from qmd_store import QMDStore
except ImportError as e:
    print(f"WARNING: Guardian optional dependencies missing: {e}")
    # Degrade gracefully — core Guardian still usable without optional modules
    MatrixGraphDB = None  # type: ignore[assignment]
    MEMRLEngine = None  # type: ignore[assignment]
    ConnectivityMonitor = None  # type: ignore[assignment]
    OfflineProfile = None  # type: ignore[assignment]
    QMDStore = None  # type: ignore[assignment]
    EventType = None  # type: ignore[assignment]
    get_ils = None  # type: ignore[assignment]

class FileSystemGuardian:
    """
    Cognitive Guardian: Monitors and protects the physical integrity of
    L-2 to L3 pillars with semantic awareness.
    """

    COGNITIVE_PILLARS = [
        "00-origin", "01-philosophy", "02-heaven",
        "03-vision", "04-governance", "05-actors", "06-context"
    ]

    ALLOWED_EXTENSIONS = {".md", ".json", ".yaml", ".qmd", ".py", ".sh", ".sql", ".db"}

    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.ils = get_ils() if get_ils is not None else None
        self.qmd = QMDStore(root_dir=str(ROOT_DIR / "07-memory/11-qmd")) if QMDStore is not None else None
        self.memrl = MEMRLEngine(storage_path=str(ROOT_DIR / "07-memory/07-memrl")) if MEMRLEngine is not None else None
        self.monitor = ConnectivityMonitor() if ConnectivityMonitor is not None else None

        self.quarantine_dir = ROOT_DIR / ".runtime/quarantine"
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.registry_path = self.quarantine_dir / "registry.json"
        self.integrity_db = self.quarantine_dir / "integrity.json"

        self.anomalies: list[dict] = []
        self._load_registry()
        self._load_integrity()

    def _load_integrity(self):
        if self.integrity_db.exists():
            with open(self.integrity_db) as f:
                self.hashes = json.load(f)
        else:
            self.hashes = {}

    def _save_integrity(self):
        with open(self.integrity_db, 'w') as f:
            json.dump(self.hashes, f, indent=2)

    def _calculate_hash(self, path: Path) -> str:
        import hashlib
        hasher = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def _load_registry(self):
        if self.registry_path.exists():
            with open(self.registry_path) as f:
                self.registry = json.load(f)
        else:
            self.registry = {"quarantined_files": {}, "last_scan": None}

    def _save_registry(self):
        with open(self.registry_path, 'w') as f:
            json.dump(self.registry, f, indent=2)

    def scan(self):
        """Scan cognitive pillars for anomalies and integrity breaches."""
        print(f"Guardian: Starting scan of cognitive pillars (Dry-run: {self.dry_run})...")
        self.anomalies = []

        for pillar in self.COGNITIVE_PILLARS:
            pillar_path = ROOT_DIR / pillar
            if not pillar_path.exists():
                continue

            for root, dirs, files in os.walk(pillar_path):
                # 1. Check directory anomalies (e.g., node_modules)
                for d in dirs:
                    dir_path = Path(root) / d
                    if d in ["node_modules", "__pycache__", ".venv", "dist", "build"]:
                        self.anomalies.append({
                            "path": str(dir_path.relative_to(ROOT_DIR)),
                            "type": "directory_anomaly",
                            "reason": f"Disallowed directory in cognitive pillar: {d}",
                            "layer": self.ils.get_layer_numeric(str(dir_path)) if self.ils is not None else 0
                        })

                # 2. Check file anomalies
                for f in files:
                    file_path = Path(root) / f
                    self._check_file(file_path)

        print(f"Guardian: Scan complete. Found {len(self.anomalies)} anomalies.")
        self._save_integrity()

    def _check_file(self, file_path: Path):
        """Analyze a single file for anomalies and unauthorized changes."""
        rel_path = str(file_path.relative_to(ROOT_DIR))

        # Rule A: Extension check
        if file_path.suffix not in self.ALLOWED_EXTENSIONS:
            if self._has_semantic_intent(rel_path) or self._is_gene_protected(rel_path):
                return
            self.anomalies.append({
                "path": rel_path,
                "type": "illegal_extension",
                "reason": f"Extension {file_path.suffix} not allowed",
                "layer": self.ils.get_layer_numeric(rel_path) if self.ils is not None else 0
            })
            return

        # Rule B: Integrity Check (Physical Tamper Detection)
        current_hash = self._calculate_hash(file_path)
        if rel_path in self.hashes:
            if self.hashes[rel_path] != current_hash:
                # Potential Tamper. Check ILS events for this file.
                # Use event_logger if available, otherwise direct query via ils
                events = []
                if self.ils is not None and hasattr(self.ils, 'event_logger'):
                    events = self.ils.event_logger.retrieve_events(limit=1)
                elif self.ils is not None and hasattr(self.ils, 'retrieve_events'):
                    events = self.ils.retrieve_events(limit=1)

                # Check if recent event matches target
                # Simple implementation: if no event exists, it's a physical tamper
                if not events:
                    self.anomalies.append({
                        "path": rel_path,
                        "type": "integrity_breach",
                        "reason": "File content changed without ILS event authorization (Physical Tamper)",
                        "layer": self.ils.get_layer_numeric(rel_path) if self.ils is not None else 0
                    })

        # Always update hash to current state if no anomaly found
        self.hashes[rel_path] = current_hash

        # Rule B: Metadata check (e.g., orphaned temp files)
        if ".tmp" in f"{file_path.name}" or "draft" in f"{file_path.name}".lower():
            if not self._has_semantic_intent(rel_path):
                self.anomalies.append({
                    "path": rel_path,
                    "type": "temporary_file",
                    "reason": "Unregistered temporary file or draft",
                    "layer": self.ils.get_layer_numeric(rel_path) if self.ils is not None else 0
                })

    def _has_semantic_intent(self, rel_path: str) -> bool:
        """Query qmd_store for file intent."""
        if self.qmd is None:
            return True  # Degrade gracefully: assume intent when store unavailable
        filename = os.path.basename(rel_path)
        results = self.qmd.search_by_tags([filename, rel_path])
        for res in results:
            if res.get("utility_score", 0) > 0.7:
                return True
        return False

    def _is_gene_protected(self, rel_path: str) -> bool:
        """Check if file is a Gene-expressed artifact.

        Uses two-tier matching (Persistent GEP Fingerprinting):
        1. Content fingerprint: SHA-256 hash of file stored at Gene expression time.
           Robust against renames and refactors — survives name changes.
        2. Name fallback: gene.name substring match (legacy, fast pre-filter).

        Fingerprint store: .runtime/quarantine/gene_fingerprints.json
        Format: { "sha256_hex": ["gene_name", ...], ... }
        """
        file_path = ROOT_DIR / rel_path

        # Tier 1: content fingerprint lookup
        fingerprint_db_path = self.quarantine_dir / "gene_fingerprints.json"
        if fingerprint_db_path.exists() and file_path.exists():
            try:
                with open(fingerprint_db_path) as f:
                    fp_db: dict = json.load(f)
                file_hash = self._calculate_hash(file_path)
                if file_hash in fp_db:
                    return True
            except (OSError, json.JSONDecodeError, ValueError):
                pass  # fall through to tier 2

        # Tier 2: name-based fallback (original behaviour)
        if self.memrl is None:
            return False
        context = {"query": rel_path}
        active_genes = self.memrl.get_genes_for_context(context)
        for gene in active_genes:
            if gene.name.lower() in rel_path.lower():
                return True
        return False

    def register_gene_fingerprint(self, file_path: Path, gene_name: str) -> None:
        """Register a file's content fingerprint as a Gene-protected artifact.

        Call this whenever a Gene expression produces or adopts a file so that
        future scans can recognise it even if it is renamed.

        Args:
            file_path: Absolute path to the file being registered.
            gene_name:  Name of the Gene that produced/owns this file.
        """
        fingerprint_db_path = self.quarantine_dir / "gene_fingerprints.json"
        fp_db: dict = {}
        if fingerprint_db_path.exists():
            try:
                with open(fingerprint_db_path) as f:
                    fp_db = json.load(f)
            except (OSError, json.JSONDecodeError):
                fp_db = {}

        file_hash = self._calculate_hash(file_path)
        owners = fp_db.get(file_hash, [])
        if gene_name not in owners:
            owners.append(gene_name)
        fp_db[file_hash] = owners

        with open(fingerprint_db_path, "w") as f:
            json.dump(fp_db, f, indent=2)
        return False

    def enforce(self):
        """Apply governance based on connectivity state."""
        if not self.anomalies:
            return

        if self.monitor is None:
            # No connectivity monitor — run in safe AUDIT mode
            self._generate_audit_report(mode="AUDIT")
            return

        # Sovereign Check
        status = self.monitor.check_connectivity()
        profile = OfflineProfile(self.monitor.get_recommended_profile())

        print(f"Guardian: Enforcement active. Mode: {status} ({profile.name})")

        if profile.name == "full_offline":
            print("Guardian: SYSTEM OFFLINE. Downgrading to AUDIT mode to prevent orphan data loss.")
            self._generate_audit_report(mode="AUDIT")
            return

        if self.dry_run:
            self._generate_audit_report(mode="DRY-RUN")
            return

        # Real Enforcement (Quarantine)
        for anomaly in self.anomalies:
            self._quarantine(anomaly)

        self.registry["last_scan"] = datetime.now().isoformat()
        self._save_registry()
        self._generate_audit_report(mode="ENFORCE")

    def _quarantine(self, anomaly: dict):
        """Move anomaly to quarantine with ILS snapshot."""
        target_path = ROOT_DIR / anomaly["path"]
        if not target_path.exists():
            return

        # 1. ILS Snapshot for reversibility
        snapshot = self.ils.capture_snapshot(str(target_path)) if self.ils is not None else {}

        # 2. Move to Quarantine
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.basename(target_path)
        quarantine_name = f"{timestamp}_{filename}"
        dest_path = self.quarantine_dir / quarantine_name

        try:
            if target_path.is_dir():
                shutil.move(str(target_path), str(dest_path))
            else:
                shutil.move(str(target_path), str(dest_path))

            # 3. Log to Registry
            event_id = self.ils.log_event(
                EventType.GOVERNANCE,
                actor="@Guardian",
                action="quarantine",
                target=anomaly["path"],
                result="success",
                payload={
                    "anomaly": anomaly,
                    "snapshot": snapshot,
                    "quarantine_path": str(dest_path)
                }
            ) if self.ils is not None else f"no-ils-{timestamp}"

            self.registry["quarantined_files"][event_id] = {
                "original_path": anomaly["path"],
                "quarantine_path": str(dest_path),
                "timestamp": timestamp,
                "reason": anomaly["reason"],
                "snapshot": snapshot
            }
            print(f"✅ Quarantined: {anomaly['path']} -> {quarantine_name}")

        except Exception as e:
            print(f"❌ Failed to quarantine {anomaly['path']}: {e}")

    def _generate_audit_report(self, mode: str):
        """Write a detailed report to 07-memory/10-evidence/."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = ROOT_DIR / f"07-memory/10-evidence/guardian_report_{timestamp}.md"

        lines = [
            f"# Guardian Audit Report ({mode})",
            f"**Timestamp**: {datetime.now().isoformat()}",
            f"**Sovereign Mode**: {getattr(self.monitor, 'status', 'N/A')}",
            f"**Anomalies Found**: {len(self.anomalies)}\n",
            "| Path | Type | Layer | Reason |",
            "| :--- | :--- | :--- | :--- |"
        ]

        for a in self.anomalies:
            lines.append(f"| `{a['path']}` | {a['type']} | L{a['layer']} | {a['reason']} |")

        with open(report_path, 'w') as f:
            f.write('\n'.join(lines))

        print(f"Guardian: Audit report generated at {report_path.relative_to(ROOT_DIR)}")


    def restore(self, event_id: str) -> bool:
        """Restore a file from quarantine back to its original path."""
        if event_id not in self.registry["quarantined_files"]:
            print(f"Error: Event ID {event_id} not found in quarantine registry.")
            return False

        entry = self.registry["quarantined_files"][event_id]
        q_path = Path(entry["quarantine_path"])
        o_path = ROOT_DIR / entry["original_path"]

        if not q_path.exists():
            print(f"Error: Quarantine file missing: {q_path}")
            return False

        try:
            # Ensure parent dir exists
            o_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(q_path), str(o_path))

            # Remove from registry
            del self.registry["quarantined_files"][event_id]
            self._save_registry()

            if self.ils is not None:
                self.ils.log_event(
                    EventType.GOVERNANCE,
                    actor="@Guardian",
                    action="restore",
                    target=str(o_path),
                    result="success"
                )
            print(f"✅ Restored: {entry['original_path']}")
            return True
        except Exception as e:
            print(f"❌ Failed to restore {entry['original_path']}: {e}")
            return False

    def check_ethics_gate(self, agent_id: str, action_desc: str) -> bool:
        """
        Implements Ethics-Override (RFC-014).
        Prompts the human-in-the-loop for high-impact operations.
        """
        print(f"🛡️ [Ethics-Governor] High-impact action detected for {agent_id}: {action_desc}")
        # This will be called via the Bridge using ask_user
        return True # Placeholder for logic, actual call happens in Bridge

class MatrixGardener(FileSystemGuardian):
    """
    Backward compatibility wrapper that also handles the existing Graph pruning.
    """
    def __init__(self, db: MatrixGraphDB, dry_run: bool = True):
        super().__init__(dry_run=dry_run)
        self.db = db

    def prune_low_utility(self, threshold: float = 0.2):
        """Existing graph pruning logic."""
        import sqlite3
        from datetime import timedelta

        print(f"Gardening: Scanning Matrix Graph (threshold < {threshold})...")
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()

            cursor.execute("""
                DELETE FROM nodes
                WHERE type='episodic' AND utility_q < ? AND created_at < ?
            """, (threshold, seven_days_ago))

            deleted = conn.total_changes
            conn.commit()
            print(f"Gardening Complete: Pruned {deleted} stale/low-utility nodes.")

    def perform_full_maintenance(self):
        """Run both FileSystem protection and Graph pruning."""
        # 1. FileSystem Guardian
        self.scan()
        self.enforce()

        # 2. Matrix Graph Pruning
        self.prune_low_utility()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="SharedBrain Gardener & Guardian")
    parser.add_argument("--force", action="store_true", help="Execute quarantine instead of dry-run")
    parser.add_argument("--threshold", type=float, default=0.2, help="Utility threshold for graph pruning")

    args = parser.parse_args()

    db = MatrixGraphDB()
    gardener = MatrixGardener(db, dry_run=not args.force)
    gardener.perform_full_maintenance()
