import datetime
import os
import sys
import time

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../10-support/01-scripts"))
)

try:
    from hive import Hive
except ImportError:
    print("Warning: Hive module not found. Running in standalone mode.")
    Hive = None

# Import Reflex
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
try:
    from reflex import reflex
except ImportError:
    print("Warning: Reflex module not found. Events will not be dispatched.")
    reflex = None


class Cronos:
    def __init__(self, interval_seconds=60):
        self.interval = interval_seconds
        self.hive = Hive() if Hive else None
        self.reflex = reflex
        self.running = False

    def start(self):
        self.running = True
        print(f"Cronos started. Heartbeat interval: {self.interval}s")
        self.log_heartbeat("START")

        try:
            while self.running:
                self.tick()
                time.sleep(self.interval)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.running = False
        print("Cronos stopped.")
        self.log_heartbeat("STOP")

    def tick(self):
        now = datetime.datetime.now()
        print(f"[{now}] Heartbeat...")

    def log_heartbeat(self, event_type):
        log_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "../../../../.sisyphus/logs")
        )
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        log_file = os.path.join(log_dir, "cronos.log")

        # Log Rotation (Simple: if > 1MB, rename to .old)
        if os.path.exists(log_file) and os.path.getsize(log_file) > 1024 * 1024:
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            os.rename(log_file, f"{log_file}.{timestamp}.old")

        log_entry = f"[{datetime.datetime.now()}] CRONOS_HEARTBEAT: {event_type}\n"

        with open(log_file, "a") as f:
            f.write(log_entry)

        # Health Monitor (Touch a file)
        health_file = os.path.join(log_dir, "cronos.health")
        with open(health_file, "w") as f:
            f.write(datetime.datetime.now().isoformat())


if __name__ == "__main__":
    cronos = Cronos(interval_seconds=5)
    cronos.start()
