import os
import time


def check_health():
    log_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.sisyphus/logs"))
    health_file = os.path.join(log_dir, "cronos.health")

    if not os.path.exists(health_file):
        print("[Monitor] Health file not found. Cronos might be down.")
        return False

    # Check if file is stale (> 2 minutes)
    mtime = os.path.getmtime(health_file)
    age = time.time() - mtime

    if age > 120:
        print(f"[Monitor] Health file is stale (age: {age:.1f}s). Cronos might be hung.")
        return False

    print(f"[Monitor] Cronos is healthy (last heartbeat: {age:.1f}s ago).")
    return True


if __name__ == "__main__":
    check_health()
