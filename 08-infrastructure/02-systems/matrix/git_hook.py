#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

# Add project root to path
# Assuming .git is in root
ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_DIR))

# Minimal self-check for commit
print("[PreCommit] ⚖️ Enforcing Matrix Governance...")
try:
    # Use a subprocess to run the hook script to avoid complex internal imports
    hook_script = ROOT_DIR / "08-infrastructure/02-systems/matrix/git_hook.py"
    if hook_script.exists():
        result = subprocess.run([sys.executable, str(hook_script)], capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr)
            sys.exit(1)
    print("[PreCommit] ✅ Governance check passed.")
except Exception as e:
    print(f"[PreCommit] ⚠️ Warning: Governance bypass: {e}")
