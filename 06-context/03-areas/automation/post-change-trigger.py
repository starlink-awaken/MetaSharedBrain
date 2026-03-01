#!/usr/bin/env python3
"""
Post-Change Closure Protocol (PCCP) Trigger Script
--------------------------------------------------
Scans for file changes and creates follow-up TODO tasks based on defined rules.
Supports Git diff integration and manual invocation.

Usage:
    python3 post_change_trigger.py [--diff] [--scan] [--dry-run]
"""

import argparse
import os
import subprocess
from datetime import datetime, timedelta
from typing import Any

import yaml

# Import Allocator
try:
    from allocator import WorkerAllocator
except ImportError:
    WorkerAllocator = None

# Constants
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_FILE = os.path.join(BASE_DIR, "06-context/30-areas/automation/templates/triggers.yaml")
TEMPLATE_FILE = os.path.join(BASE_DIR, "06-context/30-areas/automation/templates/todo-templates.yaml")
GLOBAL_TODO_FILE = os.path.join(BASE_DIR, "05-actors/04-tasks/global-todo.md")
HIVE_DIR = os.path.join(BASE_DIR, "08-infrastructure/01-hive")

# Initialize Allocator
allocator = WorkerAllocator(HIVE_DIR) if WorkerAllocator else None


def load_yaml(path: str) -> dict[str, Any]:
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading YAML {path}: {e}")
        return {}


def run_command(cmd: list[str]) -> str:
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {cmd}, Error: {e}")
        return ""


def get_git_diff_files() -> list[str]:
    """Get list of changed files from git diff (staged + unstaged + last commit)."""
    files = set()
    # Staged
    files.update(run_command(["git", "diff", "--name-only", "--cached"]).splitlines())
    # Unstaged
    files.update(run_command(["git", "diff", "--name-only"]).splitlines())
    # Last commit (if we want to check what just happened, useful for post-commit)
    files.update(run_command(["git", "diff", "--name-only", "HEAD~1", "HEAD"]).splitlines())
    return [f for f in files if f.strip()]


def match_trigger(file_path: str, triggers: dict[str, Any]) -> str | None:
    """Check if a file path matches any trigger source pattern."""
    # Convert file_path to relative path from root if needed
    if os.path.isabs(file_path):
        file_path = os.path.relpath(file_path, BASE_DIR)

    for trigger_name, rules in triggers.items():
        patterns = [p.strip() for p in rules.get("source", "").split(",")]
        # Simple glob matching simulation or use fnmatch
        import fnmatch

        for pattern in patterns:
            # removing brace expansion artifact if present, though a proper brace expansion library is better
            # For now, simplistic approach: explicit paths in config
            if fnmatch.fnmatch(file_path, pattern):
                return trigger_name
    return None


def check_condition(file_path: str, trigger_name: str, rules: dict[str, Any]) -> bool:
    """
    Check if the specific condition for the trigger is met.
    This is a simplified implementation. Real-world would parse AST or file content.
    """
    rules.get("condition", "")
    full_path = os.path.join(BASE_DIR, file_path)

    if not os.path.exists(full_path):
        return False

    if trigger_name == "rfc_implemented":
        # Check if Status is IMPLEMENTED
        try:
            with open(full_path, encoding="utf-8") as f:
                content = f.read()
                if "Status: IMPLEMENTED" in content or "**Status**: IMPLEMENTED" in content:
                    return True
        except Exception:
            return False

    elif trigger_name == "graph_updated":
        # Only trigger if file changed (already established by get_git_diff_files)
        # In scanner mode, we would check checksums.
        return True

    elif trigger_name == "tool_created":
        # Check if it looks like a new file (creation time close to now?)
        # Or rely on git 'A' status. For now, we assume if it match and exists, it triggers.
        return True

    elif trigger_name == "rule_changed":
        return True

    elif trigger_name == "fix_completed":
        # Check for [x] vs [ ]? simplified for now.
        return True

    return False


def generate_todo_content(
    trigger_name: str, rules: dict[str, Any], file_path: str, templates: dict[str, Any]
) -> str:
    template_key = rules.get("type", "")
    template_data = templates.get("templates", {}).get(template_key)

    if not template_data:
        return f"TODO: Review change in {file_path} (No template for {template_key})"

    # Context variables
    ctx = {
        "rfc_name": os.path.basename(file_path),
        "file_name": os.path.basename(file_path),
        "tool_name": os.path.basename(file_path),
        "rule_name": os.path.basename(file_path),
        "issue_description": f"Fix in {os.path.basename(file_path)}",
        "worker_name": allocator.allocate(trigger_name) if allocator else "TBD",
        "due_date": (datetime.now() + timedelta(days=rules.get("due_days", 3))).strftime(
            "%Y-%m-%d"
        ),
    }

    return template_data["content"].format(**ctx)


def append_to_global_todo(todo_content: str):
    """Appends the formatted TODO to GLOBAL_TODO.md"""
    entry = f"\n{todo_content}\n"
    # Basic appending. In production, this should parse the markdown table and inject a row.
    # For now, we append to a "Incoming PCCP Tasks" section or similar if we can find it,
    # otherwise just append to end.

    with open(GLOBAL_TODO_FILE, "a", encoding="utf-8") as f:
        f.write(entry)
    print(f"  -> Appended task to {GLOBAL_TODO_FILE}")


def main():
    parser = argparse.ArgumentParser(description="PCCP Trigger")
    parser.add_argument("--diff", action="store_true", help="Check git diff")
    parser.add_argument("--scan", action="store_true", help="Scan directory (not implemented)")
    parser.add_argument("--dry-run", action="store_true", help="Do not write files")
    args = parser.parse_args()

    print("--- PCCP Trigger Started ---")

    config = load_yaml(CONFIG_FILE)
    templates = load_yaml(TEMPLATE_FILE)
    triggers = config.get("triggers", {})

    changed_files = []
    if args.diff:
        changed_files = get_git_diff_files()
    else:
        # Default behavior: check git diff if no args
        changed_files = get_git_diff_files()

    print(f"Detected {len(changed_files)} changed files.")

    tasks_generated = 0

    for f in changed_files:
        trigger_name = match_trigger(f, triggers)
        if trigger_name:
            print(f"Match: {f} -> {trigger_name}")
            rules = triggers[trigger_name]

            if check_condition(f, trigger_name, rules):
                print(f"  Condition met for {trigger_name}")
                todo_content = generate_todo_content(trigger_name, rules, f, templates)

                if args.dry_run:
                    print(f"  [Dry Run] Would generate TODO:\n{todo_content}")
                else:
                    append_to_global_todo(todo_content)
                    tasks_generated += 1
            else:
                print(f"  Condition NOT met for {trigger_name}")

    print(f"--- PCCP Trigger Finished. Generated {tasks_generated} tasks. ---")


if __name__ == "__main__":
    main()
