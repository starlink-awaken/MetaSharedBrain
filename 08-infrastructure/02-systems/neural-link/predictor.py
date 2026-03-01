#!/usr/bin/env python3
"""
Neural Link Intent Predictor
Analyzes injected context and predicts user intent using rule-based heuristics.
"""

import argparse
import json
import re
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


class IntentPrediction:
    """Result of intent prediction."""

    def __init__(
        self,
        context_id: str,
        intent: str,
        confidence: float,
        reasoning: str,
        suggestion: str,
    ):
        self.id = str(uuid.uuid4())
        self.context_id = context_id
        self.intent = intent
        self.confidence = confidence
        self.reasoning = reasoning
        self.suggestion = suggestion
        self.timestamp = datetime.utcnow().isoformat()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "context_id": self.context_id,
            "intent": self.intent,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "suggestion": self.suggestion,
            "timestamp": self.timestamp,
        }


class IntentPredictor:
    """Rule-based intent predictor using heuristics."""

    INTENT_DEFINITIONS = {
        "research": {
            "description": "Search knowledge base or web for information",
            "keywords": [
                "research",
                "search",
                "find",
                "what is",
                "explain",
                "how to",
                "where is",
                "when was",
                "who is",
                "look up",
                "investigate",
            ],
            "actions": ["search_knowledge_base", "search_web"],
        },
        "create_rfc": {
            "description": "Create RFC for architectural changes",
            "keywords": [
                "proposal",
                "change",
                "architecture",
                "design",
                "system",
                "improve",
                "optimize",
                "refactor",
                "rewrite",
                "restructure",
            ],
            "actions": ["create_rfc_draft"],
        },
        "create_task": {
            "description": "Create task for implementation or fixes",
            "keywords": [
                "todo",
                "task",
                "fix",
                "implement",
                "add",
                "create",
                "build",
                "develop",
                "write",
                "bug",
                "issue",
                "feature",
            ],
            "actions": ["add_global_todo"],
        },
        "knowledge_query": {
            "description": "Query memory system for stored information",
            "keywords": [
                "remember",
                "where",
                "when",
                "how",
                "recall",
                "find in memory",
                "what did",
                "what do we",
                "previous",
                "earlier",
                "before",
            ],
            "actions": ["query_memory"],
        },
        "code_assist": {
            "description": "Code review, refactoring, or assistance",
            "keywords": [
                "function",
                "bug",
                "optimize",
                "refactor",
                "review",
                "improve code",
                "clean up",
                "document",
                "test",
            ],
            "actions": ["review_code", "suggest_improvements"],
        },
        "debug": {
            "description": "Analyze and fix errors",
            "keywords": [
                "error",
                "exception",
                "traceback",
                "stack trace",
                "failed",
                "crash",
                "broken",
                "doesn't work",
                "issue",
                "problem",
            ],
            "actions": ["analyze_error", "suggest_fix"],
        },
        "general": {
            "description": "General fallback intent",
            "keywords": [],
            "actions": ["store_in_memory", "summarize"],
        },
    }

    ERROR_PATTERNS = [
        r"traceback \(most recent call last\)",
        r"error[:\s]",
        r"exception[:\s]",
        r"failed",
        r"cannot",
        r"unable to",
        r"not found",
        r"connection.*refused",
        r"permission denied",
    ]

    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.contexts_dir = self.base_dir / "contexts"
        self.predictions_dir = self.base_dir / "predictions"
        self.predictions_dir.mkdir(exist_ok=True)

    def load_context(self, context_id: str) -> dict[str, Any] | None:
        """Load context from file by ID.

        Args:
            context_id: Context ID (full or partial)

        Returns:
            Context dict or None if not found
        """
        contexts = list(self.contexts_dir.glob(f"context_{context_id}*.json"))

        if not contexts:
            return None

        if len(contexts) > 1:
            print(f"Warning: Multiple contexts found for ID '{context_id}', using first")

        with open(contexts[0], encoding="utf-8") as f:
            return json.load(f)

    def predict_debug(self, context: dict[str, Any]) -> IntentPrediction | None:
        """Check if content is an error message requiring debugging.

        Args:
            context: Context dict

        Returns:
            IntentPrediction if error detected, None otherwise
        """
        content = context["content"].lower()

        for pattern in self.ERROR_PATTERNS:
            if re.search(pattern, content):
                return IntentPrediction(
                    context_id=context["id"],
                    intent="debug",
                    confidence=0.85,
                    reasoning="Detected error indicators in content",
                    suggestion=f"Analyze error: {context['content'][:100]}...",
                )

        return None

    def predict_code_assist(self, context: dict[str, Any]) -> IntentPrediction | None:
        """Check if content is code requiring assistance.

        Args:
            context: Context dict

        Returns:
            IntentPrediction if code detected, None otherwise
        """
        if context["type"] == "code":
            return IntentPrediction(
                context_id=context["id"],
                intent="code_assist",
                confidence=0.75,
                reasoning="Code content detected",
                suggestion="Review code and suggest improvements",
            )

        return None

    def predict_by_keywords(
        self,
        context: dict[str, Any],
    ) -> IntentPrediction | None:
        """Predict intent based on keyword matching.

        Args:
            context: Context dict

        Returns:
            IntentPrediction with highest keyword match, None if no matches
        """
        content = context["content"].lower()
        best_intent = None
        best_score = 0

        for intent_name, intent_def in self.INTENT_DEFINITIONS.items():
            if intent_name == "general":
                continue

            score = sum(1 for kw in intent_def["keywords"] if kw in content)

            if score > best_score:
                best_score = score
                best_intent = intent_name

        if best_intent and best_score > 0:
            intent_def = self.INTENT_DEFINITIONS[best_intent]
            confidence = min(0.9, 0.5 + (best_score * 0.1))

            return IntentPrediction(
                context_id=context["id"],
                intent=best_intent,
                confidence=confidence,
                reasoning=f"Matched {best_score} keyword(s) for {best_intent}",
                suggestion=intent_def["actions"][0],
            )

        return None

    def predict(self, context: dict[str, Any]) -> IntentPrediction:
        """Main prediction method using heuristic chain.

        Prediction order (highest confidence first):
        1. Debug detection
        2. Code assist detection
        3. Keyword matching

        Args:
            context: Context dict

        Returns:
            IntentPrediction
        """
        if prediction := self.predict_debug(context):
            return prediction

        if prediction := self.predict_code_assist(context):
            return prediction

        if prediction := self.predict_by_keywords(context):
            return prediction

        return IntentPrediction(
            context_id=context["id"],
            intent="general",
            confidence=0.3,
            reasoning="No strong signal detected",
            suggestion="Summarize and store in memory",
        )

    def save_prediction(self, prediction: IntentPrediction) -> str:
        """Save prediction to file.

        Args:
            prediction: IntentPrediction object

        Returns:
            Path to saved file
        """
        filename = f"prediction_{prediction.id[:8]}.json"
        filepath = self.predictions_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(prediction.to_dict(), f, indent=2, ensure_ascii=False)

        return str(filepath)

    def predict_and_save(
        self,
        context: dict[str, Any],
    ) -> tuple[IntentPrediction, str]:
        """Predict intent and save to file.

        Args:
            context: Context dict

        Returns:
            Tuple of (IntentPrediction, filepath)
        """
        prediction = self.predict(context)
        filepath = self.save_prediction(prediction)

        return prediction, filepath


def display_prediction(prediction: IntentPrediction, context: dict[str, Any] | None = None):
    """Display prediction in human-readable format.

    Args:
        prediction: IntentPrediction object
        context: Optional context dict for additional info
    """
    confidence_emoji = (
        "🟢" if prediction.confidence > 0.7 else "🟡" if prediction.confidence > 0.4 else "🔴"
    )

    print(f"\n{confidence_emoji} Intent Prediction:")
    print(f"   Intent: {prediction.intent}")
    print(f"   Confidence: {prediction.confidence:.2f}")
    print(f"   Reasoning: {prediction.reasoning}")
    print(f"   Suggestion: {prediction.suggestion}")
    print(f"   ID: {prediction.id[:8]}")
    print(f"   Context ID: {prediction.context_id[:8]}")

    if context:
        print("\n   Context Preview:")
        preview = context["content"][:150]
        if len(context["content"]) > 150:
            preview += "..."
        print(f"   {preview}")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Neural Link Intent Predictor - Predict user intent from context"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    predict_parser = subparsers.add_parser("predict", help="Predict intent for a context")
    predict_parser.add_argument("context_id", help="Context ID (full or partial)")
    predict_parser.add_argument("--content", help="Direct content instead of loading context")

    list_parser = subparsers.add_parser("list", help="List recent predictions")
    list_parser.add_argument("--limit", type=int, default=10, help="Max predictions to show")

    subparsers.add_parser("intents", help="List all intent categories")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    predictor = IntentPredictor()

    if args.command == "predict":
        if args.content:
            context = {
                "id": "manual",
                "type": "text",
                "content": args.content,
            }
        else:
            context = predictor.load_context(args.context_id)
            if not context:
                print(f"✗ Context not found: {args.context_id}", file=sys.stderr)
                sys.exit(1)

        prediction, filepath = predictor.predict_and_save(context)
        display_prediction(prediction, context)
        print(f"\n✓ Saved prediction: {filepath}")

    elif args.command == "list":
        predictions_dir = predictor.predictions_dir
        if not predictions_dir.exists():
            print("No predictions yet")
            return

        predictions = sorted(
            predictions_dir.glob("prediction_*.json"),
            reverse=True,
        )[: args.limit]

        print(f"Recent predictions ({len(predictions)}):")
        for pred_file in predictions:
            with open(pred_file) as f:
                pred = json.load(f)
            emoji = "🟢" if pred["confidence"] > 0.7 else "🟡" if pred["confidence"] > 0.4 else "🔴"
            print(f"  {emoji} {pred['id'][:8]} [{pred['confidence']:.2f}] {pred['intent']}")
            print(f"     {pred['suggestion']}")

    elif args.command == "intents":
        print("Intent Categories:")
        for intent_name, intent_def in IntentPredictor.INTENT_DEFINITIONS.items():
            print(f"\n  {intent_name}:")
            print(f"    Description: {intent_def['description']}")
            print(f"    Keywords: {', '.join(intent_def['keywords'][:5])}...")
            print(f"    Actions: {', '.join(intent_def['actions'])}")


if __name__ == "__main__":
    main()
