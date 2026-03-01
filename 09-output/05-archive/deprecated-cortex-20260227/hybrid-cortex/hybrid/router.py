"""
Hybrid Cortex: Model Router.
Location: 08-infrastructure/02-systems/cortex/hybrid/router.py
Description: Routes prompts to appropriate model based on criteria.
"""

import json
import re
from collections.abc import Iterator
from pathlib import Path

from .adapter import GroupAdapter

ROOT_DIR = Path(__file__).resolve().parents[4]
CONFIG_PATH = ROOT_DIR / "08-infrastructure/02-systems/config/llm-groups.yaml"
STRATEGY_DIR = Path("/Users/xiamingxing/Workspace/Skills/local/StrategyManager/templates")


class ModelRouter:
    def __init__(self, default_strategy: str = "strategy-2-balanced"):
        self.tiers = {
            "reasoning": GroupAdapter("reasoning", str(CONFIG_PATH)),
            "operational": GroupAdapter("operational", str(CONFIG_PATH)),
            "reflex": GroupAdapter("reflex", str(CONFIG_PATH)),
        }
        self.current_strategy = self._load_strategy(default_strategy)

    def _load_strategy(self, name: str) -> dict:
        path = STRATEGY_DIR / f"{name}.jsonc"
        if not path.exists():
            print(f"⚠️ [Router] Strategy {name} not found, using defaults.")
            return {}

        try:
            content = path.read_text(encoding="utf-8")
            content = re.sub(r"//.*", "", content)
            return json.loads(content)
        except Exception as e:
            print(f"❌ [Router] Failed to parse strategy {name}: {e}")
            return {}

    def route(self, prompt: str, layer: str = "L4", sensitive: bool = False) -> str:
        tier_name = self._determine_tier(prompt, layer, sensitive)
        print(f"🚦 [Router] Routing task to {tier_name} (Layer: {layer}, Sensitive: {sensitive})")

        model_override = self._get_strategy_override(tier_name)

        adapter = self.tiers.get(tier_name)
        if not adapter:
            raise ValueError(f"Invalid tier: {tier_name}")

        return adapter.generate(prompt, options={"strategy_model": model_override})

    def route_stream(self, prompt: str, layer: str = "L4", sensitive: bool = False) -> Iterator[str]:
        """Route prompt to appropriate tier and return streaming response."""
        tier_name = self._determine_tier(prompt, layer, sensitive)
        print(f"🚦 [Router] Routing stream task to {tier_name} (Layer: {layer}, Sensitive: {sensitive})")

        model_override = self._get_strategy_override(tier_name)

        adapter = self.tiers.get(tier_name)
        if not adapter:
            raise ValueError(f"Invalid tier: {tier_name}")

        return adapter.generate_stream(prompt, options={"strategy_model": model_override})

    def _get_strategy_override(self, tier: str) -> str | None:
        if not self.current_strategy:
            return None
        mapping = {"reasoning": "ultrabrain", "operational": "unspecified-high", "reflex": "quick"}
        cat = mapping.get(tier)
        return self.current_strategy.get("categories", {}).get(cat, {}).get("model")

    def _determine_tier(self, text: str, layer: str, sensitive: bool) -> str:
        if sensitive:
            return "reflex"

        if layer in ["L0", "L1"]:
            return "reasoning"
        if layer in ["L2", "L3"]:
            return "operational"

        high_complexity_keywords = ["architecture", "refactor", "conflict", "formalize", "design"]
        if any(kw in text.lower() for kw in high_complexity_keywords):
            return "reasoning"

        return "reflex"


if __name__ == "__main__":
    router = ModelRouter()

    # Test route()
    p1 = "Summarize this private meeting note."
    result1 = router.route(p1)
    print(f"Prompt: '{p1}' -> {result1}")

    p2 = "Design a distributed system architecture."
    result2 = router.route(p2)
    print(f"Prompt: '{p2}' -> {result2}")

    # Test route_stream()
    p3 = "Refactor the core axiom logic"
    print(f"\nStreaming prompt: '{p3}'")
    for chunk in router.route_stream(p3, layer="L0"):
        print(chunk, end="", flush=True)
    print("\n--- Stream complete ---")
