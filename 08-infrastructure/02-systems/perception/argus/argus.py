"""
Argus: The External Exploration Engine.
Location: 08-infrastructure/02-systems/argus/argus.py
Description: Main entry point for the Argus system.
"""

import os
import sys

# Add path to sys.path to allow imports
sys.path.append(os.path.dirname(__file__))

from analyst import Analyst
from reporter import Reporter
from scout import Scout


class Argus:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.config_path = os.path.join(
            root_dir, "08-infrastructure/02-systems/argus/watchlist.yaml"
        )
        self.scout = Scout(self.config_path)
        self.analyst = Analyst()
        self.reporter = Reporter(root_dir)

    def run(self):
        print("[Argus] Awakening...")

        # 1. Scout
        items = self.scout.fetch_all()
        if not items:
            print("[Argus] No items found. Going back to sleep.")
            return

        # 2. Analyze
        processed_items = self.analyst.analyze(items)

        # 3. Report
        self.reporter.report(processed_items)

        print("[Argus] Mission Complete.")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    argus = Argus(root)
    argus.run()
