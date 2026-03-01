import json
import os


class SkillRouter:
    def __init__(
        self, rules_path: str = "08-infrastructure/02-systems/governance/skill_rules.json"
    ):
        self.rules_path = rules_path
        self._ensure_rules_exist()
        self.rules = self._load_rules()

    def _ensure_rules_exist(self):
        if not os.path.exists(self.rules_path):
            initial_rules = {
                "frontend-ui-ux": ["ui", "frontend", "design", "css", "html", "react"],
                "git-master": ["commit", "push", "pull", "merge", "branch", "git"],
                "playwright": ["browser", "scrape", "screenshot", "navigate", "automation"],
                "ProjectHealthAudit": ["audit", "health", "review", "codebase"],
            }
            with open(self.rules_path, "w", encoding="utf-8") as f:
                json.dump(initial_rules, f, indent=2)

    def _load_rules(self) -> dict[str, list[str]]:
        with open(self.rules_path, encoding="utf-8") as f:
            return json.load(f)

    def route(self, query: str) -> list[str]:
        suggested_skills = []
        query_lower = query.lower()

        for skill, keywords in self.rules.items():
            for kw in keywords:
                if kw in query_lower:
                    suggested_skills.append(skill)
                    break

        return suggested_skills


if __name__ == "__main__":
    router = SkillRouter()
    print(f"Routing 'Create a new UI component': {router.route('Create a new UI component')}")
    print(f"Routing 'Audit the project health': {router.route('Audit the project health')}")
