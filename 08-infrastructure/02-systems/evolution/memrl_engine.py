#!/usr/bin/env python3
"""
MEMRL Reward Engine - 基于 MEMRL (Intent-Experience-Utility triplets) 的奖励分配引擎。
Integrated with qmd storage for Recursive Memory (SkillForge).
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import yaml

# Add paths for internal modules
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

try:
    from ils_core import get_ils
    from qmd_store import QMDNode, QMDStore
except ImportError:
    get_ils = None
    QMDStore = None
    QMDNode = None

class Intent:
    def __init__(self, intent_id: str, description: str, goal: str, constraints: list[str] = None):
        self.id = intent_id
        self.description = description
        self.goal = goal
        self.constraints = constraints or []
        self.created_at = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {"id": self.id, "description": self.description, "goal": self.goal, "constraints": self.constraints, "created_at": self.created_at}

class Experience:
    def __init__(self, experience_id: str, intent_id: str, action: str, result: str, feedback: float = 0.0, utility: float = 0.0, duration_seconds: float = 0.0, value_vector: dict = None):
        self.id = experience_id
        self.intent_id = intent_id
        self.action = action
        self.result = result
        self.feedback = feedback
        self.utility = utility
        self.duration_seconds = duration_seconds
        self.value_vector: dict = value_vector if value_vector is not None else {}
        self.created_at = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {"id": self.id, "intent_id": self.intent_id, "action": self.action, "result": self.result, "feedback": self.feedback, "utility": self.utility, "duration_seconds": self.duration_seconds, "value_vector": self.value_vector, "created_at": self.created_at}

class Utility:
    WEIGHTS = {"feedback": 0.4, "goal_alignment": 0.3, "constraint_penalty": 0.2, "consistency": 0.1}
    @staticmethod
    def calculate(intent: Intent, experience: Experience, history: list['Experience'] = None) -> float:
        base = (experience.feedback + 1) / 2
        goal = 1.0 if intent.goal.lower() in experience.result.lower() else 0.5
        penalty = 1.0
        for c in intent.constraints:
            if c.lower() in experience.result.lower():
                penalty *= 0.7
        consist = 0.8
        if history:
            avg = sum(e.utility for e in history) / len(history)
            consist = 1.0 if experience.utility >= avg else max(0.3, experience.utility / (avg + 0.01))
        return min(1.0, max(0.0, base*0.4 + goal*0.3 + penalty*0.2 + consist*0.1))

class Gene:
    def __init__(self, gene_id: str, name: str, pattern: str, utility: float, experience_ids: list[str], trigger_conditions: dict = None, expression_template: str = None):
        self.id = gene_id
        self.name = name
        self.pattern = pattern
        self.utility = utility
        self.experience_ids = experience_ids
        self.trigger_conditions = trigger_conditions or {"min_utility": 0.7, "context_keywords": [], "max_age_days": 30}
        self.expression_template = expression_template or "{pattern}"
        self.activation_count = 0
        self.last_activated = None
        self.created_at = datetime.now().isoformat()

    def should_activate(self, context: dict) -> bool:
        if context.get("current_utility", 1.0) < self.trigger_conditions.get("min_utility", 0.7):
            return False
        kws = self.trigger_conditions.get("context_keywords", [])
        if kws:
            txt = context.get("query", "").lower()
            if not any(k.lower() in txt for k in kws):
                return False
        return True

    def activate(self, context: dict) -> str:
        self.activation_count += 1
        self.last_activated = datetime.now().isoformat()
        return self.expression_template.format(pattern=self.pattern, name=self.name, utility=self.utility, **context)

    @staticmethod
    def from_dict(data: dict) -> 'Gene':
        g = Gene(data['id'], data['name'], data['pattern'], data['utility'], data.get('experience_ids', []), data.get('trigger_conditions'), data.get('expression_template'))
        g.activation_count = data.get('activation_count', 0)
        g.last_activated = data.get('last_activated')
        g.created_at = data.get('created_at')
        return g

    def to_qmd_node(self) -> Any:
        if not QMDNode:
            return None
        content = f"# Gene: {self.name}\n\n## Pattern\n{self.pattern}\n\n## Triggers\n{yaml.dump(self.trigger_conditions, default_flow_style=False)}\n## Expression Template\n{self.expression_template}\n\n## Sources\n{', '.join(self.experience_ids)}\n"
        node = QMDNode(node_id=self.id, node_type="thematic", content=content, tags=["gene", "evolution", "capability", self.name.lower()], utility_score=self.utility)
        node.title = f"Gene: {self.name}"
        return node

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "pattern": self.pattern, "utility": self.utility, "experience_ids": self.experience_ids, "trigger_conditions": self.trigger_conditions, "expression_template": self.expression_template, "activation_count": self.activation_count, "last_activated": self.last_activated, "created_at": self.created_at}

class MEMRLEngine:
    def __init__(self, storage_path: str | None = None, qmd_store: Optional['QMDStore'] = None):
        if storage_path is None:
            storage_path = str(ROOT_DIR / "07-memory/07-memrl")
        self.storage_path = Path(storage_path)
        self.qmd_store = qmd_store or (QMDStore() if QMDStore else None)
        self.ils = get_ils() if get_ils else None
        self.intents: dict[str, Intent] = {}
        self.experiences: dict[str, Experience] = {}
        self.genes: dict[str, Gene] = {}
        self._load()

    def _load(self):
        self.storage_path.mkdir(parents=True, exist_ok=True)
        for n, c in [("intents", self.intents), ("experiences", self.experiences), ("genes", self.genes)]:
            p = self.storage_path / f"{n}.json"
            if p.exists():
                with open(p) as f:
                    data = json.load(f)
                    for i in data:
                        if n == "genes":
                            c[i['id']] = Gene.from_dict(i)
                        elif n == "experiences":
                            c[i['id']] = Experience(i['id'], i['intent_id'], i['action'], i['result'], i.get('feedback', 0.0), i.get('utility', 0.0), i.get('duration_seconds', 0.0), i.get('value_vector', {}))
                        else:
                            c[i['id']] = Intent(i['id'], i['description'], i['goal'], i.get('constraints', []))

    def _save(self):
        for n, c in [("intents", self.intents), ("experiences", self.experiences), ("genes", self.genes)]:
            with open(self.storage_path / f"{n}.json", 'w') as f:
                json.dump([v.to_dict() for v in c.values()], f, indent=2)

    def capture_intent(self, description: str, goal: str, constraints: list[str] = None) -> str:
        id = f"intent-{len(self.intents) + 1:04d}"
        self.intents[id] = Intent(id, description, goal, constraints)
        self._save()
        return id

    def add_experience(self, intent_id: str, action: str, result: str, feedback: float = 0.0) -> str:
        if intent_id not in self.intents:
            raise ValueError("Not found")
        id = f"exp-{len(self.experiences) + 1:04d}"
        exp = Experience(id, intent_id, action, result, feedback)
        exp.utility = Utility.calculate(self.intents[intent_id], exp)
        self.experiences[id] = exp
        self._save()
        return id

    def get_genes_for_context(self, context: dict) -> list[Gene]:
        active = []
        for g in self.genes.values():
            if g.should_activate(context):
                active.append(g)
        return sorted(active, key=lambda g: g.utility, reverse=True)

    def get_utility(self, intent_id: str) -> float | None:
        """Return average utility score for all experiences of an intent."""
        if intent_id not in self.intents:
            return None
        exps = [e for e in self.experiences.values() if e.intent_id == intent_id]
        if not exps:
            return 0.0
        return sum(e.utility for e in exps) / len(exps)

    def distill_gene(self, intent_id: str, min_utility: float = 0.7) -> str | None:
        exps = [e for e in self.experiences.values() if e.intent_id == intent_id and e.utility >= min_utility]
        if not exps:
            return None
        intent = self.intents[intent_id]
        id = f"gene-{len(self.genes) + 1:04d}"
        best = max(exps, key=lambda e: e.utility)
        gene = Gene(id, f"Gene_{intent.goal[:20]}".replace(" ", "_"), best.action, sum(e.utility for e in exps)/len(exps), [e.id for e in exps], {"min_utility": min_utility, "context_keywords": intent.goal.lower().split()[:5], "max_age_days": 30})
        if self.ils:
            try:
                self.ils.authorize("@SkillForge", "distill", f"genes/{id}", target_layer=4, actor_layer=3)
            except Exception:
                return None
        if self.ils and self.ils.taste_scanner:
            if self.ils.taste_scanner.evaluate_taste(gene.pattern).get("taste_score", 0.5) < 0.4:
                return None
        if self.qmd_store:
            self.qmd_store.add_node(gene.to_qmd_node())
        self.genes[id] = gene
        self._save()
        return id
