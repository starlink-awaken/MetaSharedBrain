#!/usr/bin/env python3
"""
RFC Executor - Automated RFC Execution System
================================================
Scans for APPROVED RFCs and automatically generates implementation tasks.
Tracks execution progress and updates status.

Usage:
    python3 rfc-executor.py [--scan] [--execute] [--dry-run]
    python3 rfc-executor.py --status          # Show execution metrics

Exit Codes:
    0 - Success
    1 - Error

Authority: P1-4 RFC Execution Rate Optimization
Version: 1.0.0
"""

import argparse
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

# Import Allocator
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from allocator import WorkerAllocator
except ImportError:
    WorkerAllocator = None

# Constants
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RFC_ACTIVE_DIR = os.path.join(BASE_DIR, "06-context/30-areas/rfc/active")
RFC_ARCHIVE_DIR = os.path.join(BASE_DIR, "06-context/30-areas/rfc/archive")
GLOBAL_TODO_FILE = os.path.join(BASE_DIR, "05-actors/04-tasks/global-todo.md")
EVENT_LOG_FILE = os.path.join(BASE_DIR, "07-memory/02-state/event_log.db")
HIVE_DIR = os.path.join(BASE_DIR, "08-infrastructure/01-hive")
INVENTORY_FILE = os.path.join(BASE_DIR, "06-context/30-areas/rfc/active/RFC_INVENTORY_EPOCH_BETA.csv")

# Initialize Allocator
allocator = WorkerAllocator(HIVE_DIR) if WorkerAllocator else None

# RFC Status that should trigger execution
EXECUTABLE_STATUSES = {"APPROVED", "PENDING_APPROVAL", "ENACTED"}


def load_yaml(path: str) -> dict[str, Any]:
    """Load YAML file."""
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        print(f"Error loading YAML {path}: {e}")
        return {}


def parse_frontmatter(content: str) -> dict[str, Any] | None:
    """Parse YAML frontmatter from RFC content."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if not match:
        return None
    try:
        return yaml.safe_load(match.group(1))
    except Exception:
        return None


def find_rfc_files(status_filter: set = None) -> list[tuple[Path, dict[str, Any]]]:
    """
    Find RFC files, optionally filtered by status    Returns list of.
 (file_path, frontmatter) tuples.
    """
    rfc_files = []
    search_dirs = [RFC_ACTIVE_DIR, RFC_ARCHIVE_DIR]

    for search_dir in search_dirs:
        if not os.path.exists(search_dir):
            continue

        for md_file in Path(search_dir).rglob("*.md"):
            # Skip non-RFC files
            if md_file.name.lower() in ("readme.md", "index.md"):
                continue
            if not (md_file.name.startswith("rfc--") or "rfc-" in md_file.name.lower()):
                continue

            try:
                content = md_file.read_text(encoding="utf-8")
                frontmatter = parse_frontmatter(content)

                if frontmatter is None:
                    continue

                status = frontmatter.get("Status", "").upper()

                if status_filter and status not in status_filter:
                    continue

                rfc_files.append((md_file, frontmatter))
            except Exception as e:
                print(f"Error reading {md_file}: {e}")
                continue

    return rfc_files


def calculate_execution_rate() -> dict[str, Any]:
    """
    Calculate current RFC execution rate metrics.
    Returns dict with counts and rate percentage.
    """
    all_rfcs = find_rfc_files()
    status_counts = {}

    for _, fm in all_rfcs:
        status = fm.get("Status", "UNKNOWN").upper()
        status_counts[status] = status_counts.get(status, 0) + 1

    total = len(all_rfcs)
    implemented = status_counts.get("IMPLEMENTED", 0)
    executable = sum(status_counts.get(s, 0) for s in EXECUTABLE_STATUSES)

    # Execution rate: IMPLEMENTED / (IMPLEMENTED + APPROVED + PENDING + ENACTED)
    eligible = implemented + executable
    rate = (implemented / eligible * 100) if eligible > 0 else 0.0

    return {
        "total": total,
        "implemented": implemented,
        "executable": executable,
        "status_counts": status_counts,
        "execution_rate": round(rate, 2),
        "last_updated": datetime.now().isoformat()
    }


def generate_execution_task(rfc_path: Path, frontmatter: dict[str, Any]) -> str:
    """Generate implementation task content for an APPROVED RFC."""
    title = frontmatter.get("Title", rfc_path.name)
    owner = frontmatter.get("Owner", "@-keeper")
    created = frontmatter.get("Created", datetime.now().strftime("%Y-%m-%d"))

    # Determine worker
    worker = allocator.allocate("rfc", {"domain": "implementation"}) if allocator else "@-keeper"

    task = f"""
## RFC Execution Task

| Field | Value |
|-------|-------|
| **RFC** | [{title}]({rfc_path.relative_to(BASE_DIR)}) |
| **Status** | APPROVED → IN_PROGRESS |
| **Owner** | {owner} |
| **Created** | {created} |
| **Executor** | {worker} |
| **Due** | {(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")} |

### Execution Checklist
- [ ] Review RFC requirements
- [ ] Create implementation plan
- [ ] Execute implementation
- [ ] Update Status to IMPLEMENTED
- [ ] Document implementation results

---
*Auto-generated by RFC Executor*
"""
    return task


def append_to_global_todo(task_content: str):
    """Append task to global TODO."""
    with open(GLOBAL_TODO_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n{task_content}\n")
    print(f"  -> Appended task to {GLOBAL_TODO_FILE}")


def update_rfc_status(rfc_path: Path, new_status: str = "IMPLEMENTED"):
    """Update RFC frontmatter status."""
    try:
        content = rfc_path.read_text(encoding="utf-8")

        # Replace Status in frontmatter
        new_content = re.sub(
            r"(Status:\s*)(\w+)",
            rf"\g<1>{new_status}",
            content,
            flags=re.MULTILINE
        )

        # Also handle **Status**: format
        new_content = re.sub(
            r"(\*\*Status\*\*:\s*)(\w+)",
            rf"\g<1>{new_status}",
            new_content,
            flags=re.MULTILINE
        )

        rfc_path.write_text(new_content, encoding="utf-8")
        print(f"  -> Updated {rfc_path.name} to {new_status}")
        return True
    except Exception as e:
        print(f"  -> Error updating status: {e}")
        return False


def scan_and_execute(dry_run: bool = False) -> dict[str, Any]:
    """
    Scan for APPROVED RFCs and generate execution tasks.
    Returns execution summary.
    """
    print("--- RFC Executor: Scanning for executable RFCs ---")

    # Find APPROVED RFCs
    approved_rfcs = find_rfc_files(status_filter=EXECUTABLE_STATUSES)

    print(f"Found {len(approved_rfcs)} RFCs with executable status")

    tasks_created = 0
    rfcs_processed = []

    for rfc_path, frontmatter in approved_rfcs:
        title = frontmatter.get("Title", rfc_path.name)
        print(f"  Processing: {title}")

        # Generate execution task
        task_content = generate_execution_task(rfc_path, frontmatter)

        if dry_run:
            print(f"  [Dry Run] Would create task for {title}")
        else:
            append_to_global_todo(task_content)
            tasks_created += 1

        rfcs_processed.append({
            "path": str(rfc_path),
            "title": title,
            "status": frontmatter.get("Status")
        })

    # Get updated metrics
    metrics = calculate_execution_rate()

    return {
        "rfcs_found": len(approved_rfcs),
        "tasks_created": tasks_created,
        "dry_run": dry_run,
        "metrics": metrics,
        "processed": rfcs_processed
    }


def show_status():
    """Display current execution metrics."""
    metrics = calculate_execution_rate()

    print("=" * 60)
    print("RFC Execution Metrics")
    print("=" * 60)
    print(f"Total RFCs:          {metrics['total']}")
    print(f"Implemented:          {metrics['implemented']}")
    print(f"Executable (Pending): {metrics['executable']}")
    print(f"Execution Rate:       {metrics['execution_rate']}%")
    print("-" * 60)
    print("Status Breakdown:")
    for status, count in sorted(metrics['status_counts'].items()):
        print(f"  {status}: {count}")
    print("=" * 60)
    print(f"Last Updated: {metrics['last_updated']}")

    # Alert if rate below threshold
    if metrics['execution_rate'] < 30:
        print(f"\n⚠️  ALERT: Execution rate {metrics['execution_rate']}% is below 30% threshold!")
        print("    Run: python3 rfc-executor.py --scan")


def main():
    parser = argparse.ArgumentParser(description="RFC Executor - Automated RFC Execution")
    parser.add_argument("--scan", action="store_true", help="Scan and generate execution tasks")
    parser.add_argument("--execute", action="store_true", help="Execute (same as scan)")
    parser.add_argument("--dry-run", action="store_true", help="Preview without making changes")
    parser.add_argument("--status", action="store_true", help="Show execution metrics")
    parser.add_argument("--update-status", metavar="RFC_FILE", help="Update RFC status to IMPLEMENTED")
    args = parser.parse_args()

    # Default: show status
    if args.status or not any([args.scan, args.execute, args.update_status]):
        show_status()
        return

    # Scan and execute
    if args.scan or args.execute:
        result = scan_and_execute(dry_run=args.dry_run)
        print("\n--- Summary ---")
        print(f"RFCs found: {result['rfcs_found']}")
        print(f"Tasks created: {result['tasks_created']}")
        print(f"Execution rate: {result['metrics']['execution_rate']}%")

    # Update specific RFC status
    if args.update_status:
        rfc_path = Path(args.update_status)
        if rfc_path.exists():
            update_rfc_status(rfc_path)
        else:
            print(f"Error: File not found: {rfc_path}")


if __name__ == "__main__":
    main()
