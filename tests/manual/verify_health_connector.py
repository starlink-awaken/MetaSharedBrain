import sys
from pathlib import Path

# Add system paths
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/pao"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/03-core/Observability"))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from health_connector import HealthMetricsConnector  # noqa: E402


def verify_connector():
    print("🚀 [Verify] Starting HealthMetricsConnector Validation...")

    # 1. Instantiate
    connector = HealthMetricsConnector(root_dir=str(ROOT_DIR))

    # 2. Test Sync
    success = connector.sync_to_dashboard()

    if success:
        print("✅ [Verify] Metrics synced successfully.")

        # 3. Check physical file
        output_file = ROOT_DIR / "09-output/04-visuals/metrics-v2.json"
        if output_file.exists():
            print(f"✅ [Verify] Output file detected: {output_file}")

            size = output_file.stat().st_size
            print(f"📊 [Verify] Data Size: {size} bytes")
        else:
            print("❌ [Verify] Output file MISSING.")
    else:
        print("❌ [Verify] Sync failed.")


if __name__ == "__main__":
    verify_connector()
