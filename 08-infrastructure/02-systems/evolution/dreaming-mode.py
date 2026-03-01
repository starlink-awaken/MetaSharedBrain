"""
DreamingMode: Core Memory Consolidation & Knowledge Simulation Engine
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The Dreaming Mode implements the system's sleep cycle where:
1. M1 (Dialectic) experiences are processed into M2 (Knowledge) shards
2. Simulations test knowledge stability against L0 (Heaven) rules
3. Consolidated insights are archived for long-term wisdom

Architecture:
  M1 (07-memory/08-dialectic/) → Distill → M2 (07-memory/05-knowledge/)
                                    ↓
                              Simulate (vs L0)
                                    ↓
                              Archive (06-archive/)

Authority: 08-infrastructure/02-systems/evolution/
Layer: L4 (Infrastructure)
"""

import hashlib
import os
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any


class MemoryHierarchyManager:
    """Manages M1-M4 memory hierarchy and consolidation lifecycle."""

    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.m1_dialectic = self.base_path / "07-memory/08-dialectic"
        self.m2_knowledge = self.base_path / "07-memory/05-knowledge"
        self.m3_learnings = self.base_path / "07-memory/07-memrl"
        self.m4_archive = self.base_path / "07-memory/12-archive"
        self.heaven_rules = self.base_path / "02-heaven"

        self._validate_hierarchy()

    def _validate_hierarchy(self) -> None:
        """Verify M1-M4 memory layer structure exists."""
        for path in [self.m1_dialectic, self.m2_knowledge, self.m3_learnings, self.m4_archive]:
            if not path.exists():
                raise FileNotFoundError(f"Memory layer missing: {path}")

    def get_unconsolidated_files(self) -> list[Path]:
        """
        Scan M1 for unconsolidated dialectic files.
        Files are unconsolidated if:
        - Status != CONSOLIDATED
        - No corresponding entry in M2
        """
        unconsolidated = []

        for file_path in self.m1_dialectic.rglob("*.md"):
            if file_path.is_file():
                # Check if file has consolidation marker
                if not self._is_consolidated(file_path):
                    unconsolidated.append(file_path)

        return sorted(unconsolidated)

    def _is_consolidated(self, file_path: Path) -> bool:
        """Check if a file has been consolidated to M2."""
        try:
            content = file_path.read_text(encoding="utf-8")
            # Look for consolidation marker
            if "Status: CONSOLIDATED" in content:
                return True
            # Check if corresponding shard exists in M2
            shard_name = self._generate_shard_name(file_path)
            return (self.m2_knowledge / shard_name).exists()
        except Exception:
            return False

    @staticmethod
    def _generate_shard_name(source_file: Path) -> str:
        """Generate M2 shard filename from M1 source."""
        stem = source_file.stem
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        return f"knowledge-from-{stem}-{timestamp}.md"


class DialecticDistiller:
    """Distills M1 dialectic into M2 knowledge shards."""

    def __init__(self, heaven_rules_path: Path):
        self.heaven_rules_path = heaven_rules_path
        self.l0_rules = self._load_l0_rules()

    def _load_l0_rules(self) -> dict[str, Any]:
        """Load L0 meta-rules from heaven layer."""
        rules = {
            "coherence_principle": {
                "description": "All layers must maintain coherence with L0",
                "enforcement": "mandatory",
            },
            "hierarchy_law": {
                "description": "Lower layers obey constraints from higher layers",
                "enforcement": "mandatory",
            },
            "parsimony_law": {
                "description": "Minimize fractures; maximize alignment",
                "enforcement": "mandatory",
            },
        }

        # Try to load actual rules from heaven layer
        try:
            for rule_file in (self.heaven_rules_path / "03-constraint").glob("*.md"):
                rules[f"L0_{rule_file.stem}"] = {"source": str(rule_file), "enforced": True}
        except Exception:
            pass

        return rules

    def distill(self, dialectic_file: Path) -> tuple[str, dict[str, Any]]:
        """
        Distill a dialectic file into a knowledge shard.

        Returns:
            (shard_content, metadata)
        """
        content = dialectic_file.read_text(encoding="utf-8")

        # Parse frontmatter
        frontmatter = self._extract_frontmatter(content)
        body = self._extract_body(content)

        # Extract key insights
        insights = self._extract_insights(body, frontmatter)

        # Generate knowledge shard
        shard_content = self._generate_shard(
            source_file=dialectic_file, insights=insights, frontmatter=frontmatter
        )

        metadata = {
            "source": str(dialectic_file),
            "insights_count": len(insights),
            "consolidated_at": datetime.now().isoformat(),
            "l0_rules_applied": list(self.l0_rules.keys()),
        }

        return shard_content, metadata

    @staticmethod
    def _extract_frontmatter(content: str) -> dict[str, Any]:
        """Extract YAML frontmatter."""
        match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if not match:
            return {}

        frontmatter = {}
        for line in match.group(1).split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                frontmatter[key.strip()] = value.strip()

        return frontmatter

    @staticmethod
    def _extract_body(content: str) -> str:
        """Extract body after frontmatter."""
        parts = content.split("---\n", 2)
        return parts[2] if len(parts) > 2 else content

    def _extract_insights(self, body: str, frontmatter: dict[str, Any]) -> list[str]:
        """Extract key insights from dialectic content."""
        insights = []

        # Extract headings and key sections
        headings = re.findall(r"^#+\s+(.+)$", body, re.MULTILINE)
        insights.extend(headings[:5])  # Take top 5 headings

        # Extract numbered lists or bullets as insights
        bullets = re.findall(r"^[-•*]\s+(.+)$", body, re.MULTILINE)
        insights.extend(bullets[:5])

        # Add frontmatter insights
        if "Target" in frontmatter:
            insights.append(f"Target: {frontmatter['Target']}")

        return [i for i in insights if i]  # Remove empty strings

    def _generate_shard(
        self, source_file: Path, insights: list[str], frontmatter: dict[str, Any]
    ) -> str:
        """Generate M2 knowledge shard with proper metadata."""

        shard_type = frontmatter.get("Type", "Knowledge")
        owner = frontmatter.get("Owner", "@System")

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        shard = f"""---
Type: {shard_type}
Status: ACTIVE
Version: '1.0'
Owner: '{owner}'
Authority: 07-memory/INDEX.md
Created: '{datetime.now().strftime("%Y-%m-%d")}'
Updated: '{datetime.now().strftime("%Y-%m-%d")}'
Layer: L4
Constraint: REQUIRED
Shard: Consolidation
Tags:
  - consolidated
  - from-dialectic
---

# Knowledge Shard: {source_file.stem}

**Consolidated:** {timestamp}
**Source:** {source_file.name}

---

## 📌 Core Insights

"""

        for i, insight in enumerate(insights, 1):
            shard += f"{i}. {insight}\n"

        shard += """
---

## 🔗 L0 Rules Applied

"""
        for rule_name in self.l0_rules.keys():
            shard += f"- {rule_name}\n"

        shard += f"""
---

## 📊 Consolidation Metadata

| Field | Value |
|-------|-------|
| Source | {source_file.name} |
| Type | {shard_type} |
| Owner | {owner} |
| Timestamp | {timestamp} |

"""

        return shard


class KnowledgeSimulator:
    """Simulates knowledge stability against L0 rules."""

    def __init__(self, heaven_rules_path: Path):
        self.heaven_rules_path = heaven_rules_path
        self.l0_rules = self._load_l0_rules()

    def _load_l0_rules(self) -> list[str]:
        """Load L0 rules for simulation."""
        return [
            "coherence_maintained",
            "hierarchy_preserved",
            "no_contradictions",
            "parsimony_respected",
        ]

    def simulate(self, shard_content: str) -> tuple[bool, list[str]]:
        """
        Simulate knowledge against L0 rules.

        Returns:
            (is_stable, issues_found)
        """
        issues = []

        # Test 1: Coherence check
        if not self._check_coherence(shard_content):
            issues.append("Coherence violation: Shard contradicts L0 principles")

        # Test 2: Hierarchy check
        if not self._check_hierarchy(shard_content):
            issues.append("Hierarchy violation: Layer constraints not respected")

        # Test 3: Contradiction check
        if self._has_contradictions(shard_content):
            issues.append("Internal contradictions detected in shard")

        # Test 4: Metadata check
        if not self._check_metadata(shard_content):
            issues.append("Metadata incomplete: Missing required fields")

        is_stable = len(issues) == 0

        return is_stable, issues

    def _check_coherence(self, content: str) -> bool:
        """Check if shard maintains coherence with L0."""
        # Basic check: ensure shard has proper structure
        required_patterns = [r"Status:\s*ACTIVE", r"Layer:\s*L4", r"Type:"]
        return all(re.search(pattern, content) for pattern in required_patterns)

    def _check_hierarchy(self, content: str) -> bool:
        """Check if shard respects hierarchy."""
        # Ensure L4 content doesn't claim higher authority
        if re.search(r"Layer:\s*(L0|L1|L2|L3)(?!\s*-)", content):
            return False
        return True

    def _has_contradictions(self, content: str) -> bool:
        """Detect simple contradictions."""
        # Check for contradictory status markers
        if "DRAFT" in content and "ACTIVE" in content:
            return True
        return False

    def _check_metadata(self, content: str) -> bool:
        """Verify required metadata fields."""
        required_fields = ["Type:", "Status:", "Layer:", "Owner:", "Created:"]
        return all(field in content for field in required_fields)


class ArchivalSystem:
    """Manages archival of processed M1 files."""

    def __init__(self, base_path: Path):
        self.base_path = base_path
        self.archive_path = base_path / "07-memory/12-archive"
        self.archive_path.mkdir(parents=True, exist_ok=True)

    def archive(self, source_file: Path, metadata: dict[str, Any]) -> Path:
        """
        Archive a consolidated M1 file to M4.

        Returns:
            Path to archived file
        """
        # Create archive subdirectory by date
        archive_date = datetime.now().strftime("%Y/%m/%d")
        archive_subdir = self.archive_path / archive_date
        archive_subdir.mkdir(parents=True, exist_ok=True)

        # Add consolidation marker to source
        consolidation_marker = self._create_consolidation_marker(metadata)

        # Archive file
        archive_filename = f"{source_file.stem}-archived.md"
        archive_path = archive_subdir / archive_filename

        # Copy with consolidation metadata
        content = source_file.read_text(encoding="utf-8")

        # Append consolidation metadata
        archived_content = content + "\n\n---\n\n" + consolidation_marker

        archive_path.write_text(archived_content, encoding="utf-8")

        return archive_path

    def _create_consolidation_marker(self, metadata: dict[str, Any]) -> str:
        """Create consolidation record."""
        marker = f"""## 🗂️ Consolidation Record

**Archived:** {metadata.get("consolidated_at", "N/A")}
**Insights Extracted:** {metadata.get("insights_count", 0)}
**L0 Rules Applied:** {len(metadata.get("l0_rules_applied", []))}

### Rules Applied
"""
        for rule in metadata.get("l0_rules_applied", []):
            marker += f"- {rule}\n"

        return marker


class DreamingMode:
    """
    Main orchestrator for memory consolidation and knowledge simulation.

    Workflow:
    1. Scan M1 for unconsolidated dialectics
    2. Distill each into M2 knowledge shards
    3. Simulate against L0 rules
    4. Archive processed M1 files to M4
    5. Generate consolidation report
    """

    def __init__(self, base_path: str | None = None):
        if base_path is None:
            base_path = str(
                Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"
            )

        self.base_path = Path(base_path)
        self.is_dreaming = False
        self.session_id = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]

        # Initialize subsystems
        self.memory_manager = MemoryHierarchyManager(str(self.base_path))
        self.distiller = DialecticDistiller(self.base_path / "02-heaven")
        self.simulator = KnowledgeSimulator(self.base_path / "02-heaven")
        self.archival = ArchivalSystem(self.base_path)

        # Session stats
        self.stats = {
            "start_time": None,
            "end_time": None,
            "files_processed": 0,
            "shards_created": 0,
            "simulations_passed": 0,
            "simulations_failed": 0,
            "files_archived": 0,
            "consolidation_report": [],
        }

    def enter_dream(self) -> dict[str, Any]:
        """
        Enter dreaming mode and execute full consolidation pipeline.

        Returns:
            Consolidation report with statistics
        """
        print("🌙 [DreamingMode] Entering offline simulation...")
        print(f"   Session ID: {self.session_id}")

        self.is_dreaming = True
        self.stats["start_time"] = datetime.now().isoformat()

        try:
            # Phase 1: Scan unconsolidated files
            print("\n[Phase 1] Scanning M1 dialectic layer...")
            unconsolidated = self.memory_manager.get_unconsolidated_files()
            print(f"   Found {len(unconsolidated)} unconsolidated files")

            # Phase 2: Distill and consolidate
            print("\n[Phase 2] Distilling into M2 knowledge shards...")
            for i, source_file in enumerate(unconsolidated, 1):
                print(f"   [{i}/{len(unconsolidated)}] Processing {source_file.name}")
                self._consolidate_file(source_file)

            # Phase 3: Simulation report
            print("\n[Phase 3] Simulation Summary")
            self._print_simulation_report()

            # Phase 4: Archive and cleanup
            print("\n[Phase 4] Archiving consolidated dialectics...")
            print(f"   {self.stats['files_archived']} files archived to M4")

        except Exception as e:
            print(f"❌ [DreamingMode] Error: {e}")
            raise
        finally:
            self.is_dreaming = False
            self.stats["end_time"] = datetime.now().isoformat()
            print("\n☀️ [DreamingMode] Awakening. Insights consolidated.")

        return self.stats

    def _consolidate_file(self, source_file: Path) -> None:
        """Consolidate a single dialectic file."""
        try:
            # Distill
            shard_content, metadata = self.distiller.distill(source_file)
            self.stats["shards_created"] += 1

            # Simulate
            is_stable, issues = self.simulator.simulate(shard_content)

            if is_stable:
                self.stats["simulations_passed"] += 1
                print("      ✅ Simulation passed")
            else:
                self.stats["simulations_failed"] += 1
                print(f"      ⚠️  Simulation issues: {issues[0]}")
                metadata["simulation_issues"] = issues

            # Write shard to M2
            shard_name = self.memory_manager._generate_shard_name(source_file)
            shard_category = self._classify_shard(source_file)
            shard_path = self.memory_manager.m2_knowledge / shard_category / shard_name
            shard_path.parent.mkdir(parents=True, exist_ok=True)
            shard_path.write_text(shard_content, encoding="utf-8")
            print(f"      📝 Shard: {shard_path.relative_to(self.base_path)}")

            # Archive M1
            self.archival.archive(source_file, metadata)
            self.stats["files_archived"] += 1

            # Record in report
            self.stats["consolidation_report"].append(
                {
                    "source": source_file.name,
                    "shard": shard_name,
                    "stable": is_stable,
                    "insights": metadata.get("insights_count", 0),
                    "issues": issues,
                }
            )

            self.stats["files_processed"] += 1

        except Exception as e:
            print(f"      ❌ Error: {e}")

    @staticmethod
    def _classify_shard(source_file: Path) -> str:
        """Classify shard category from source."""
        stem = source_file.stem.lower()

        if "algorithm" in stem or "coding" in stem:
            return "coding"
        elif "architecture" in stem:
            return "architecture"
        elif "knowledge" in stem:
            return "knowledge"
        elif "research" in stem:
            return "research"
        else:
            return "general"

    def _print_simulation_report(self) -> None:
        """Print simulation results."""
        total = self.stats["simulations_passed"] + self.stats["simulations_failed"]

        if total == 0:
            print("   No simulations run")
            return

        passed = self.stats["simulations_passed"]
        failed = self.stats["simulations_failed"]

        print(f"   Total: {total}")
        print(f"   ✅ Passed: {passed} ({100 * passed // total if total else 0}%)")
        print(f"   ⚠️  Failed: {failed} ({100 * failed // total if total else 0}%)")

    def get_status(self) -> dict[str, Any]:
        """Get current dreaming session status."""
        return {"session_id": self.session_id, "is_dreaming": self.is_dreaming, "stats": self.stats}


def main():
    """CLI entry point for DreamingMode."""
    base_path = os.environ.get(
        "SHAREDBRAIN_PATH",
        str(Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"),
    )

    dreamer = DreamingMode(base_path)
    report = dreamer.enter_dream()

    # Print final report
    print("\n" + "=" * 60)
    print("📊 CONSOLIDATION REPORT")
    print("=" * 60)
    print(f"Session: {dreamer.session_id}")
    print(f"Duration: {report['start_time']} → {report['end_time']}")
    print(f"Files processed: {report['files_processed']}")
    print(f"Shards created: {report['shards_created']}")
    print(f"Simulations: {report['simulations_passed']}✅ {report['simulations_failed']}⚠️")
    print(f"Files archived: {report['files_archived']}")
    print("=" * 60)


class NeuralPulsarIntegration:
    """Optional integration with Neural Pulsar for autonomous triggering."""

    def __init__(self, base_path: str | None = None):
        self.base_path = (
            Path(base_path)
            if base_path
            else Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"
        )
        self.trigger_config = self._load_trigger_config()

    def _load_trigger_config(self) -> dict[str, Any]:
        """Load auto-trigger configuration from heaven layer."""
        config = {
            "token_threshold": 10000,
            "decision_point_trigger": True,
            "time_interval_minutes": 30,
            "manual_invoke": True,
            "enabled": True,
        }

        trigger_file = self.base_path / "02-heaven/04-dynamics/auto-trigger.md"
        if trigger_file.exists():
            try:
                content = trigger_file.read_text(encoding="utf-8")
                if "enabled" in content.lower() and "false" not in content.lower():
                    config["enabled"] = True
            except Exception:
                pass

        return config

    def should_trigger_dreaming(self, context: dict[str, Any]) -> tuple[bool, str]:
        """
        Determine if dreaming mode should be triggered based on context.

        Returns:
            (should_trigger, reason)
        """
        if not self.trigger_config["enabled"]:
            return False, "DreamingMode not enabled"

        token_count = context.get("token_count", 0)
        threshold = self.trigger_config["token_threshold"]

        if token_count > threshold:
            return True, f"Token threshold exceeded ({token_count}/{threshold})"

        elapsed_minutes = context.get("session_duration_minutes", 0)
        interval = self.trigger_config["time_interval_minutes"]

        if elapsed_minutes >= interval:
            return True, f"Time interval reached ({elapsed_minutes}min)"

        if context.get("decision_detected"):
            return True, "Decision point detected"

        if context.get("manual_trigger"):
            return True, "Manual trigger requested"

        return False, "No trigger conditions met"

    def register_with_pulsar(self, pulsar_callback: callable | None = None) -> None:
        """Register DreamingMode as a Neural Pulsar task (optional)."""
        if pulsar_callback:
            pulsar_callback(
                {
                    "task_name": "dreaming_mode_consolidation",
                    "description": "Memory consolidation and knowledge simulation",
                    "trigger_type": "token_threshold | time_interval | manual",
                    "enabled": self.trigger_config["enabled"],
                    "handler": lambda ctx: self._handle_pulsar_trigger(ctx),
                }
            )

    def _handle_pulsar_trigger(self, context: dict[str, Any]) -> dict[str, Any]:
        """Handle Neural Pulsar trigger event."""
        should_trigger, reason = self.should_trigger_dreaming(context)

        if should_trigger:
            try:
                dreamer = DreamingMode(str(self.base_path))
                stats = dreamer.enter_dream()
                return {"status": "success", "trigger_reason": reason, "consolidation_stats": stats}
            except Exception as e:
                return {"status": "error", "trigger_reason": reason, "error": str(e)}
        else:
            return {"status": "skipped", "trigger_reason": reason}


def create_pulsar_hook(base_path: str | None = None) -> callable:
    """
    Create a callable hook for Neural Pulsar integration.

    Usage in Neural Pulsar daemon:
        pulsar.register_task(create_pulsar_hook("/path/to/sharedbrain"))
    """
    integrator = NeuralPulsarIntegration(base_path)

    def pulsar_hook(context: dict[str, Any]) -> dict[str, Any]:
        return integrator._handle_pulsar_trigger(context)

    return pulsar_hook


if __name__ == "__main__":
    main()
