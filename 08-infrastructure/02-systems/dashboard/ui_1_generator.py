import json
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent.parent.resolve()


class UI1Generator:
    def __init__(self):
        self.output_path = ROOT_DIR / "09-output/04-visuals/dashboard.md"
        self.capability_path = (
            ROOT_DIR / "08-infrastructure/02-systems/skillforge/capability-matrix.json"
        )

    def generate(self):
        print("📊 [UI-1] Generating system dashboard...")

        with open(self.capability_path, encoding="utf-8") as f:
            capabilities = json.load(f)

        active_count = sum(1 for c in capabilities.values() if c["status"] == "ACTIVE")

        content = "# 🖥️ SharedBrain UI-1 Dashboard\n\n"
        content += f"**Last Update**: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        content += "**System Epoch**: 3 (Symbiosis)\n"
        content += f"**Active Capabilities**: {active_count}/{len(capabilities)}\n\n"

        content += "## 🧩 Capability Matrix\n"
        content += "| Feature | Layer | Status | Description |\n"
        content += "| :--- | :--- | :--- | :--- |\n"

        for _key, info in capabilities.items():
            status_icon = "🟢" if info["status"] == "ACTIVE" else "🟡"
            content += f"| {info['name']} | {info.get('layer', 'N/A')} | {status_icon} {info['status']} | {info['description']} |\n"

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(content, encoding="utf-8")
        print(f"✅ [UI-1] Dashboard generated at {self.output_path}")


if __name__ == "__main__":
    gen = UI1Generator()
    gen.generate()
