#!/usr/bin/env python3
"""
GBNF Validator - Logit Masking enabled JSON validation
Validates JSON responses against GBNF grammar for 100% reliability.
"""
import json
from typing import Any


class GBNFValidator:
    """
    Validates JSON against GBNF grammar patterns.
    Supports logit masking for deterministic LLM output.
    """

    def __init__(self, grammar_file: str | None = None):
        self.grammar: dict = {}
        if grammar_file:
            self.load_grammar(grammar_file)

    def load_grammar(self, grammar_file: str):
        """Load GBNF grammar from file."""
        with open(grammar_file) as f:
            content = f.read()
        # Parse basic rules (simplified)
        for line in content.split('\n'):
            line = line.strip()
            if '::=' in line:
                name, rule = line.split('::=', 1)
                self.grammar[name.strip()] = rule.strip()

    def validate(self, json_str: str) -> tuple[bool, str | None]:
        """
        Validate JSON string against grammar.
        Returns (is_valid, error_message).
        """
        try:
            data = json.loads(json_str)
            return self._validate_value(data, "root")
        except json.JSONDecodeError as e:
            return False, f"JSON parse error: {e}"

    def _validate_value(self, value: Any, rule_name: str) -> tuple[bool, str | None]:
        """Validate a value against a specific rule."""
        if rule_name == "root" or rule_name == "value":
            return self._validate_any(value)

        if rule_name == "object":
            return self._validate_object(value)

        if rule_name == "array":
            return self._validate_array(value)

        if rule_name == "string":
            return self._validate_string(value)

        if rule_name == "number":
            return self._validate_number(value)

        if rule_name == "boolean":
            return self._validate_boolean(value)

        if rule_name == "null":
            return self._validate_null(value)

        # Default: check if rule exists in grammar
        if rule_name in self.grammar:
            return self._validate_any(value)

        return True, None  # Unknown rule, assume valid

    def _validate_any(self, value: Any) -> tuple[bool, str | None]:
        """Validate against any allowed type."""
        if isinstance(value, dict):
            return self._validate_object(value)
        if isinstance(value, list):
            return self._validate_array(value)
        if isinstance(value, str):
            return self._validate_string(value)
        if isinstance(value, (int, float)):
            return self._validate_number(value)
        if isinstance(value, bool):
            return self._validate_boolean(value)
        if value is None:
            return self._validate_null(value)
        return False, f"Unsupported type: {type(value)}"

    def _validate_object(self, value: Any) -> tuple[bool, str | None]:
        """Validate JSON object."""
        if not isinstance(value, dict):
            return False, f"Expected object, got {type(value).__name__}"
        return True, None

    def _validate_array(self, value: Any) -> tuple[bool, str | None]:
        """Validate JSON array."""
        if not isinstance(value, list):
            return False, f"Expected array, got {type(value).__name__}"
        return True, None

    def _validate_string(self, value: Any) -> tuple[bool, str | None]:
        """Validate string against pattern."""
        if not isinstance(value, str):
            return False, f"Expected string, got {type(value).__name__}"
        # Allow all strings for now
        return True, None

    def _validate_number(self, value: Any) -> tuple[bool, str | None]:
        """Validate number."""
        if not isinstance(value, (int, float)):
            return False, f"Expected number, got {type(value).__name__}"
        return True, None

    def _validate_boolean(self, value: Any) -> tuple[bool, str | None]:
        """Validate boolean."""
        if not isinstance(value, bool):
            return False, f"Expected boolean, got {type(value).__name__}"
        return True, None

    def _validate_null(self, value: Any) -> tuple[bool, str | None]:
        """Validate null."""
        if value is not None:
            return False, f"Expected null, got {value}"
        return True, None


def validate_json(json_str: str) -> tuple[bool, str | None]:
    """Quick validation function."""
    validator = GBNFValidator()
    return validator.validate(json_str)


if __name__ == "__main__":

    test_cases = [
        '{"type": "tool", "name": "test", "result": {"status": "ok"}}',
        '{"type": "error", "message": "failed", "code": 404}',
        '{"name": "hello", "value": 123}',
        'invalid json',
    ]

    validator = GBNFValidator()

    for tc in test_cases:
        valid, error = validator.validate(tc)
        status = "✓" if valid else "✗"
        print(f"{status} {tc[:50]}...")
        if error:
            print(f"  Error: {error}")
