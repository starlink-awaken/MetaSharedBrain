import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

try:
    from signature_manager import SignatureManager

    mgr = SignatureManager()
except ImportError:
    print("CRITICAL: SignatureManager not found.")
    sys.exit(1)


def scan_and_baseline():
    """Scans support scripts and registers their logic signatures."""
    support_dir = ROOT_DIR / "10-support"
    scripts = list(support_dir.glob("**/*.py"))

    print(f"📡 Found {len(scripts)} scripts in {support_dir}. Starting baseline scan...")

    count = 0
    for script_path in scripts:
        try:
            with open(script_path) as f:
                content = f.read()

            # Extract signature via AST
            sig = mgr.extract_signature(content)

            # Register as 'approved' (Baseline)
            mgr.register_signature(sig, status="approved")

            count += 1
            if count % 10 == 0:
                print(f"✅ Indexed {count}/{len(scripts)}: {script_path.name}")

        except Exception as e:
            print(f"⚠️ Failed to index {script_path.name}: {e}")

    print(f"\n🏆 Baseline complete. {count} logic signatures registered as APPROVED.")


if __name__ == "__main__":
    scan_and_baseline()
