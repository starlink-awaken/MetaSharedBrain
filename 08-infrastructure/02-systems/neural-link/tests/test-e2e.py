#!/usr/bin/env python3
"""
End-to-end test for Neural Link Prototype
Tests injecting context and predicting intent.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from injector import ContextInjector
from predictor import IntentPredictor


def test_error_detection():
    print("Test 1: Error Detection")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    error_text = """
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    connect_database()
ConnectionError: Database unreachable
"""

    context = injector.inject_error(error_text)
    prediction, _ = predictor.predict_and_save(context.to_dict())

    assert prediction.intent == "debug", f"Expected 'debug', got '{prediction.intent}'"
    assert prediction.confidence > 0.7, f"Expected confidence > 0.7, got {prediction.confidence}"

    print(f"✓ Intent: {prediction.intent}")
    print(f"✓ Confidence: {prediction.confidence:.2f}")
    print()


def test_research_detection():
    print("Test 2: Research Query Detection")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    research_text = "What is the best way to implement caching in Python?"

    context = injector.inject_manual(research_text, "text")
    prediction, _ = predictor.predict_and_save(context.to_dict())

    assert prediction.intent == "research", f"Expected 'research', got '{prediction.intent}'"
    assert prediction.confidence >= 0.5, f"Expected confidence >= 0.5, got {prediction.confidence}"

    print(f"✓ Intent: {prediction.intent}")
    print(f"✓ Confidence: {prediction.confidence:.2f}")
    print()


def test_code_detection():
    print("Test 3: Code Content Detection")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    code_text = """
def calculate_fibonacci(n):
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)
"""

    context = injector.inject_manual(code_text, "code")
    prediction, _ = predictor.predict_and_save(context.to_dict())

    assert prediction.intent == "code_assist", f"Expected 'code_assist', got '{prediction.intent}'"
    assert prediction.confidence > 0.6, f"Expected confidence > 0.6, got {prediction.confidence}"

    print(f"✓ Intent: {prediction.intent}")
    print(f"✓ Confidence: {prediction.confidence:.2f}")
    print()


def test_rfc_detection():
    print("Test 4: RFC Creation Detection")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    rfc_text = "We need to improve the system architecture and optimize performance"

    context = injector.inject_manual(rfc_text, "text")
    prediction, _ = predictor.predict_and_save(context.to_dict())

    assert prediction.intent == "create_rfc", f"Expected 'create_rfc', got '{prediction.intent}'"
    assert prediction.confidence >= 0.5, f"Expected confidence >= 0.5, got {prediction.confidence}"

    print(f"✓ Intent: {prediction.intent}")
    print(f"✓ Confidence: {prediction.confidence:.2f}")
    print()


def test_general_fallback():
    print("Test 5: General Intent Fallback")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    ambiguous_text = "Hello world"

    context = injector.inject_manual(ambiguous_text, "text")
    prediction, _ = predictor.predict_and_save(context.to_dict())

    assert prediction.intent == "general", f"Expected 'general', got '{prediction.intent}'"
    assert prediction.confidence < 0.5, f"Expected confidence < 0.5, got {prediction.confidence}"

    print(f"✓ Intent: {prediction.intent}")
    print(f"✓ Confidence: {prediction.confidence:.2f}")
    print()


def test_file_persistence():
    print("Test 6: File Persistence")
    print("-" * 40)

    injector = ContextInjector()
    predictor = IntentPredictor()

    context = injector.inject_manual("Test content", "text")
    filepath = injector.save_context(context)

    assert Path(filepath).exists(), f"Context file not found: {filepath}"

    prediction, pred_filepath = predictor.predict_and_save(context.to_dict())

    assert Path(pred_filepath).exists(), f"Prediction file not found: {pred_filepath}"

    with open(pred_filepath) as f:
        pred_data = json.load(f)

    assert pred_data["intent"] == prediction.intent
    assert pred_data["confidence"] == prediction.confidence

    print(f"✓ Context saved: {filepath}")
    print(f"✓ Prediction saved: {pred_filepath}")
    print()


if __name__ == "__main__":
    print("=" * 50)
    print("Neural Link End-to-End Tests")
    print("=" * 50)
    print()

    tests = [
        test_error_detection,
        test_research_detection,
        test_code_detection,
        test_rfc_detection,
        test_general_fallback,
        test_file_persistence,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ FAILED: {e}")
            print()
            failed += 1
        except Exception as e:
            print(f"✗ ERROR: {e}")
            print()
            failed += 1

    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)

    sys.exit(0 if failed == 0 else 1)
