import ast


class TasteScanner:
    """
    RFC-009 Completion: Architectural Symmetry (Taste) Scanner (L-2).
    Evaluates code implementation 'beauty' and 'symmetry' based on
    the 12-Dimensional Framework from Philosophy Layer.
    """

    def __init__(self):
        self.metrics = {"minimalism": 1.0, "symmetry": 1.0, "redesign_entropy": 0.0}

    def evaluate_taste(self, source_code: str) -> dict[str, float]:
        """Calculates Architect's Taste score (0.0 - 1.0)."""
        try:
            tree = ast.parse(source_code)
            # 1. Symmetry: Ratio of logic vs. boilerplate
            classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
            methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]

            if not classes and not methods:
                symmetry_score = 0.3
            else:
                symmetry_score = 1.0 if len(classes) * 3 >= len(methods) else 0.5
        except (SyntaxError, ValueError):
            # Fallback for non-python content (Text, shell scripts, etc.)
            symmetry_score = 0.4

        # 2. Minimalism: Inverse of file length/complexity
        line_count = len(source_code.splitlines())
        # Penalize extremely short or long files
        if line_count < 5:
            minimalism_score = 0.5
        else:
            minimalism_score = 1.0 / (1.0 + (line_count / 100.0))  # Faster decay

        # 3. Final Taste Aggregation
        final_score = (symmetry_score * 0.4) + (minimalism_score * 0.6)

        return {
            "taste_score": round(final_score, 3),
            "symmetry": symmetry_score,
            "minimalism": round(minimalism_score, 3),
        }
