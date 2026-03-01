import re


class ModelRuleEngine:
    def __init__(self):
        self.forbidden_patterns = [
            re.compile(r"^\*\*([a-zA-Z]+)\*\*:\s*", re.MULTILINE),
            re.compile(r"as any", re.IGNORECASE),
            re.compile(r"@ts-ignore", re.IGNORECASE),
        ]

    def validate_output(self, content: str) -> list[str]:
        violations = []
        for pattern in self.forbidden_patterns:
            if pattern.search(content):
                violations.append(f"ModelRule: Forbidden pattern detected: {pattern.pattern}")
        return violations
