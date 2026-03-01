from typing import Any

from adapters.sensor_adapter import SensorAdapter
from L3_Reasoning import ReasoningEngine
from L4_Context import ContextPipeline


class HybridCortex:
    def __init__(self, root_dir: str = None):
        self.engine = ReasoningEngine(root_dir)
        self.context_pipeline = ContextPipeline()
        self.sensor_adapter = SensorAdapter()

        # Simple processors for now
        # self.context_pipeline.add_processor(timestamp_processor)
        # self.context_pipeline.add_processor(user_intent_processor)

    def process(self, query: str, context: dict[str, Any] = None, mode: str = "auto") -> str:
        # Check for direct sensor commands (Priority 0)
        if query.startswith("/scan ") or query.startswith("/research "):
            target = query.split(" ", 1)[1]
            return self.sensor_adapter.acquire_knowledge(target)

        if query.startswith("/read "):
            target = query.split(" ", 1)[1]
            return self.sensor_adapter.acquire_knowledge(target, sensor_type="document")

        # Context Processing (L4)
        enriched_context = self.context_pipeline.process(query, context or {})

        if mode == "auto":
            complexity = enriched_context.get("complexity", "low")
            mode = "analysis" if complexity == "high" else "intuition"

        # === Phase 1: Initial Thought (L3) ===
        response = self.engine.think(query, enriched_context, mode)

        # === Phase 2: Gap Detection & Reflection (Curiosity Loop) ===
        gap = self.engine.detect_gap(response)

        if gap:
            print(f"[HybridCortex] Knowledge Gap Detected: {gap}")
            print("[HybridCortex] Triggering Autonomous Research...")

            # Formulate a search query based on the gap
            # For now, we use the original query, but ideally we'd extract the missing entity
            search_target = self.engine.formulate_search(query, enriched_context)

            # Acquire new knowledge (L0 Sensor)
            # We treat everything as a "web" search for now unless it looks like a file
            sensor_type = (
                "document"
                if search_target.startswith("/") or search_target.endswith(".pdf")
                else "web"
            )
            new_knowledge = self.sensor_adapter.acquire_knowledge(
                search_target, sensor_type=sensor_type
            )

            # Inject new knowledge into context
            enriched_context["sensor_data"] = new_knowledge
            enriched_context["previous_thought"] = response

            print("[HybridCortex] Re-thinking with new knowledge...")

            # Re-Think (L3)
            # We force 'analysis' mode for the second pass to ensure careful integration
            final_response = self.engine.think(query, enriched_context, mode="analysis")
            return final_response

        return response
