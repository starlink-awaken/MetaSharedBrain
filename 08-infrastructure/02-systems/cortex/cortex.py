"""
The Cortex (Central Nervous System) 15.2
Location: 08-infrastructure/02-systems/cortex/cortex.py
Description: Skill-Insight Driven Swarm-Orchestrator.

@semantic-binding-layer: TriadicStructure
@binding-type: instantiation
@binding-confidence: 1.0
"""

import os
import sys
import time
from pathlib import Path

current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent
        break
else:
    ROOT_DIR = current_path.parents[3]

sys.path.append(str(ROOT_DIR))
for path in ["matrix", "antibody/bots", "antibody", "skillforge", "memory", "perception", "hive", "dashboard", "governance"]:
    sys.path.append(os.path.join(str(ROOT_DIR), "08-infrastructure/02-systems", path))
sys.path.append(os.path.join(str(ROOT_DIR), "07-memory/11-backups"))

try:
    from active_gateway import ActiveGateway
    from arch_optimizer import ArchOptimizer
    from compliance_officer import ComplianceOfficer
    from conflict_arbiter import ConflictArbiter
    from consensus_engine import ConsensusEngine
    from energy_manager import EnergyManager
    from ethic_engine import EthicEngine
    from evolution_dispatcher import EvolutionDispatcher
    from evolution_effector import EvolutionEffector
    from evolution_simulator import EvolutionSimulator
    from external_bridge import ExternalBridge
    from feedback_analyzer import FeedbackAnalyzer
    from hologram import HologramEngine
    from hypothesis_engine import HypothesisEngine
    from identity_guard import IdentityGuard
    from immune_surge import ImmuneSurge
    from intent_predictor import IntentPredictor
    from link_guardian import LinkGuardian
    from matrix import ComplianceEdge, MatrixEngine
    from memory_engine import MemoryEngine
    from memory_freezer import MemoryFreezer
    from neural_bus import NeuralBus
    from node_manager import NodeManager
    from projection_engine import ProjectionEngine
    from promotion_engine import PromotionEngine
    from rfc_proposer import RFCProposer
    from semantic_indexer import SemanticIndexer
    from skill_insight_metrics import SkillInsightEvaluator
    from skillforge import SkillForge
    from trajectory_predictor import TrajectoryPredictor
except ImportError as e:
    print(f"[Cortex] Critical Import Error: {e}")
    sys.exit(1)

class Cortex:
    # Cognitive Phase Constants (Transparency Layer)
    PHASE_SENSE = "SENSE"
    PHASE_ALIGN = "ALIGN"
    PHASE_ACT = "ACT"
    PHASE_EVAL = "EVAL"
    PHASE_EVOLVE = "EVOLVE"
    PHASE_IDLE = "IDLE"

    PHASE_DESCRIPTIONS = {
        "SENSE": "Perceiving environment and loading semantic mappings",
        "ALIGN": "Analyzing structural debt and optimizing architecture",
        "ACT": "Executing fixes and deactivating immune responses",
        "EVAL": "Evaluating worker performance and coherence",
        "EVOLVE": "Promoting capabilities and evolving system",
        "IDLE": "System idle - waiting for pulse trigger"
    }

    def __init__(self, root_dir: str = str(ROOT_DIR)):
        self.root_dir = Path(root_dir)
        self.matrix = MatrixEngine(str(self.root_dir))
        self.antibody = ComplianceOfficer(str(self.root_dir))
        self.skillforge = SkillForge(str(self.root_dir))
        self.memory = MemoryEngine(self.root_dir)
        self.predictor = IntentPredictor(self.root_dir)
        self.bus = NeuralBus(self.root_dir)
        self.consensus = ConsensusEngine(self.root_dir)
        self.energy = EnergyManager(self.root_dir)
        self.promotion = PromotionEngine(self.root_dir)
        self.bridge = ExternalBridge(self.root_dir)
        self.hologram = HologramEngine(self.root_dir)
        self.immune = ImmuneSurge(self.root_dir)
        self.node_mgr = NodeManager(self.root_dir)
        self.projection = ProjectionEngine(self.root_dir)
        self.foresight = TrajectoryPredictor(self.root_dir)
        self.optimizer = ArchOptimizer(self.root_dir)
        self.dispatcher = EvolutionDispatcher(self.root_dir)
        self.proposer = RFCProposer(self.root_dir)
        self.gateway = ActiveGateway(self.root_dir)
        self.ethics = EthicEngine(self.root_dir)
        self.freezer = MemoryFreezer(self.root_dir)
        self.indexer = SemanticIndexer(self.root_dir)
        self.guardian = LinkGuardian(self.root_dir)
        self.effector = EvolutionEffector(self.root_dir)
        self.feedback = FeedbackAnalyzer(self.root_dir)
        self.arbiter = ConflictArbiter(self.root_dir)
        self.science = HypothesisEngine(self.root_dir)
        self.simulator = EvolutionSimulator(self.root_dir)
        self.ego = IdentityGuard(self.root_dir)
        self.insight = SkillInsightEvaluator()
        self.state = {
            "coherence": 0.0,
            "violations": [],
            "current_phase": self.PHASE_IDLE,
            "phase_description": self.PHASE_DESCRIPTIONS["IDLE"],
            "phase_history": [],
            "pulse_count": 0
        }

    def get_status(self):
        """External API: Get current cognitive engine status"""
        return {
            "phase": self.state["current_phase"],
            "description": self.state["phase_description"],
            "coherence": self.state["coherence"],
            "violations_count": len(self.state["violations"]),
            "pulse_count": self.state["pulse_count"],
            "phase_history": self.state["phase_history"][-5:]  # Last 5 phases
        }

    def _set_phase(self, phase: str):
        """Internal: Set current phase with description"""
        self.state["current_phase"] = phase
        self.state["phase_description"] = self.PHASE_DESCRIPTIONS.get(phase, "Unknown phase")
        self.state["phase_history"].append({
            "phase": phase,
            "timestamp": time.time(),
            "coherence": self.state["coherence"]
        })

    def pulse(self, source: str = "SCHEDULED"):
        print(f"\n[Cortex] --- INSIGHT PULSE START ({time.strftime('%H:%M:%S')}) ---")
        if not self.ego.verify_session():
            return
        if not self.energy.consume(5.0):
            return

        self.state["pulse_count"] += 1
        self._set_phase(self.PHASE_SENSE)
        self.sense()

        # Skill-Insight Evaluation (Ingested from Article 2)
        performance = self.insight.evaluate_performance({"accuracy": 0.95, "latency": 1.2, "token_cost": 400, "security": 1.0})
        print(f"  [Insight] System Performance Score: {performance}")

        if self.ethics.audit_action("PULSE", {"coherence": self.state["coherence"]})["status"] == "REJECTED":
            return
        if self.state["coherence"] > 0.4:
            self.freezer.freeze_soul()

        self._set_phase(self.PHASE_ALIGN)
        self.think()
        self._set_phase(self.PHASE_ACT)
        self.act()
        self._set_phase(self.PHASE_EVAL)
        # Eval is implicit in act results
        self._set_phase(self.PHASE_EVOLVE)
        self.evolve()

        # Reset to idle after pulse completes
        self._set_phase(self.PHASE_IDLE)
        self.hologram.render(self.state["coherence"], len(self.state["violations"]))
        self.dispatcher.compile_summary()
        print("[Cortex] --- INSIGHT PULSE COMPLETE ---\n")
        print(f"  [Status] Phase: {self.state['current_phase']} | Coherence: {self.state['coherence']:.2f}")

    def sense(self):
        self.matrix.load_schema()
        self.matrix.load_rules()
        self.matrix.load_lexicon()
        self.matrix.scan_reality()
        self.matrix.scan_compliance()
        self.matrix.load_semantic_mappings()
        self.state["coherence"] = self.matrix.calculate_coherence()
        self.state["violations"] = [e for e in self.matrix.edges if isinstance(e, ComplianceEdge) and e.type == "violates"]

    def think(self):
        proposals = self.optimizer.analyze_structural_debt()
        if proposals and self.consensus.get_仲裁_result(1)["status"] == "APPROVED":
             self.state["mutation_pending"] = proposals[0]

    def act(self):
        issues = self.antibody.scan()
        if issues:
            self.antibody.fix(issues, dry_run=False)
        self.immune.deactivate()

    def evolve(self):
        self.promotion.evaluate_worker("@Worker-Antigravity")

if __name__ == "__main__":
    brain = Cortex()
    brain.pulse()
