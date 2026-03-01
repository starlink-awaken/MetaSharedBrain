import json
import logging
import re
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class PredictionError(Exception):
    """Raised when prediction cannot be made."""

    pass


class ColdStartError(PredictionError):
    """Raised when insufficient history exists for prediction."""

    pass


@dataclass
class Prediction:
    """Result of intent prediction with metadata."""

    command: str
    confidence: float
    trajectory: list[str]  # Multi-step look-ahead
    source: str  # "trajectory", "global_freq", "fallback", "semantic"
    is_cold_start: bool
    depth: int  # How many steps ahead
    semantic_similarity: float = 0.0  # Semantic match score


class IntentPredictor:
    """
    Production-ready Intent Predictor with Trajectory Prediction.

    Features:
    - Semantic intent clustering via keyword similarity
    - Multi-step trajectory prediction (Markov chains with N > 1)
    - Cold-start handling with fallback strategies
    - Observability (confidence scores, metadata)
    """

    def __init__(self, db_path: str = "07-memory/02-state/event_log.db"):
        self.db_path = db_path
        self._trajectory_cache: dict[
            str, dict[str, tuple[float, int]]
        ] = {}  # {cmd: {next: (conf, count)}}
        self._global_stats: dict[str, int] = {}  # {cmd: frequency}
        self._intent_clusters: dict[str, set] = {}  # {cluster_name: {cmd1, cmd2, ...}}
        self._min_similarity_threshold = 0.6
        self._trajectory_depth = 2  # Default to 2-step prediction

    def predict_next_intent(self, top_k: int = 1) -> Prediction:
        """
        Predicts the next user intent(s) based on historical command sequences.

        Returns:
            Prediction: Contains command, confidence, trajectory, source, and metadata

        Raises:
            PredictionError: If prediction cannot be made even with fallbacks
        """
        commands = self._get_recent_commands(limit=100)

        if len(commands) == 0:
            return self._handle_cold_start(is_empty=True)

        if len(commands) < 2:
            return self._handle_cold_start(is_sparse=True, commands=commands)

        # Build semantic intent clusters (one-time cache)
        if not self._intent_clusters:
            self._build_intent_clusters(commands)

        # Build transition graph
        transitions = self._build_semantic_transitions(commands)

        # Build global statistics (for cold-start fallback)
        if not self._global_stats:
            self._global_stats = dict(Counter(commands))

        # Predict trajectory
        last_cmd = commands[-1]

        try:
            prediction = self._predict_trajectory(
                last_cmd, transitions, depth=self._trajectory_depth
            )
            prediction.is_cold_start = False
            return prediction
        except (KeyError, ValueError) as e:
            logger.warning(
                f"[IntentPredictor] Failed to predict from trajectory: {e}. Using fallback."
            )
            return self._fallback_to_global_frequency(last_cmd)

    def _predict_trajectory(
        self, start_cmd: str, transitions: dict[str, list[tuple[str, float]]], depth: int = 2
    ) -> Prediction:
        """
        Multi-step look-ahead using Markov chain with confidence scores.

        Args:
            start_cmd: Starting command
            transitions: {cmd: [(next_cmd, confidence), ...]}
            depth: Number of steps to predict

        Returns:
            Prediction with multi-step trajectory

        Raises:
            KeyError: If start_cmd not in transitions
        """
        if start_cmd not in transitions or not transitions[start_cmd]:
            raise KeyError(f"No transitions from {start_cmd}")

        trajectory = []
        current = start_cmd
        total_confidence = 1.0

        for _step in range(depth):
            if current not in transitions or not transitions[current]:
                break

            next_cmd, conf = transitions[current][0]  # Top prediction
            trajectory.append(next_cmd)
            total_confidence *= conf
            current = next_cmd

        if not trajectory:
            raise ValueError(f"Could not build trajectory from {start_cmd}")

        return Prediction(
            command=trajectory[0],
            confidence=total_confidence if total_confidence > 0 else 0.0,
            trajectory=trajectory,
            source="trajectory",
            is_cold_start=False,
            depth=len(trajectory),
        )

    def _build_semantic_transitions(
        self, commands: list[str]
    ) -> dict[str, list[tuple[str, float]]]:
        """
        Build transition graph with semantic similarity scoring.
        Mimics Synapse's hybrid retrieval pattern (keyword overlap + BM25).

        Returns:
            {current_cmd: [(next_cmd, confidence), ...]} sorted by confidence
        """
        transitions: dict[str, list[tuple[str, int]]] = defaultdict(lambda: defaultdict(int))

        # Collect raw transitions
        for i in range(len(commands) - 1):
            current = commands[i]
            next_cmd = commands[i + 1]
            transitions[current][next_cmd] += 1

        # Score with semantic similarity + frequency
        scored_transitions: dict[str, list[tuple[str, float]]] = {}

        for current, nexts in transitions.items():
            total_count = sum(nexts.values())
            scored = []

            for next_cmd, count in nexts.items():
                # Frequency-based confidence (P(next | current))
                frequency_conf = count / total_count

                # Semantic similarity (keyword overlap between command names)
                semantic_sim = self._keyword_similarity(current, next_cmd)

                # Hybrid score: 0.7 * frequency + 0.3 * semantic
                # (Pattern from Synapse hybrid_retrieve)
                combined_score = 0.7 * frequency_conf + 0.3 * semantic_sim

                scored.append((next_cmd, combined_score))

            # Sort by confidence, descending
            scored_transitions[current] = sorted(scored, key=lambda x: x[1], reverse=True)

        return scored_transitions

    def _build_intent_clusters(self, commands: list[str]) -> None:
        """
        Cluster semantically similar commands into Intent Classes.
        Threshold: 0.6 similarity (from Synapse Protocol).
        """
        unique_commands = list(set(commands))

        for i, cmd in enumerate(unique_commands):
            if cmd in self._intent_clusters:
                continue

            cluster = {cmd}
            for other_cmd in unique_commands[i + 1 :]:
                if other_cmd not in self._intent_clusters:
                    sim = self._keyword_similarity(cmd, other_cmd)
                    if sim >= self._min_similarity_threshold:
                        cluster.add(other_cmd)

            cluster_name = self._extract_intent_class(cmd)
            self._intent_clusters[cluster_name] = cluster

    def _keyword_similarity(self, cmd1: str, cmd2: str) -> float:
        """
        Compute Jaccard-style keyword overlap (simulating Synapse keyword_overlap_score).

        Args:
            cmd1, cmd2: Command strings to compare

        Returns:
            Float in [0, 1]: 0 = no overlap, 1 = identical
        """

        # Extract terms from command (split by common delimiters)
        def extract_terms(cmd: str) -> set:
            terms = re.split(r"[\s_\-./]+", cmd.lower())
            return {t for t in terms if len(t) > 1}

        terms1 = extract_terms(cmd1)
        terms2 = extract_terms(cmd2)

        if not terms1 or not terms2:
            return 1.0 if cmd1 == cmd2 else 0.0

        intersection = len(terms1 & terms2)
        union = len(terms1 | terms2)

        return intersection / max(union, 1)

    def _extract_intent_class(self, command: str) -> str:
        """Extract semantic intent class from command name."""
        if any(
            w in command.lower() for w in ["read", "get", "fetch", "query", "search", "retrieve"]
        ):
            return "RETRIEVE"
        elif any(
            w in command.lower() for w in ["write", "append", "modify", "edit", "create", "add"]
        ):
            return "EDIT"
        elif any(w in command.lower() for w in ["delete", "remove", "drop", "clear"]):
            return "DELETE"
        elif any(w in command.lower() for w in ["execute", "run", "process", "apply", "submit"]):
            return "EXECUTE"
        elif any(
            w in command.lower() for w in ["status", "check", "validate", "verify", "info", "list"]
        ):
            return "INSPECT"
        else:
            return "OTHER"

    def _handle_cold_start(
        self, is_empty: bool = False, is_sparse: bool = False, commands: list[str] = None
    ) -> Prediction:
        """
        Handle cold-start scenarios gracefully.
        Fallback chain:
        1. Use most common commands (global frequency)
        2. Use default safe commands
        """
        logger.warning(
            f"[IntentPredictor] Cold-start detected: "
            f"is_empty={is_empty}, is_sparse={is_sparse}, history_size={len(commands or [])}"
        )

        if self._global_stats:
            most_common_cmd = max(self._global_stats, key=self._global_stats.get)
            return Prediction(
                command=most_common_cmd,
                confidence=self._global_stats[most_common_cmd] / sum(self._global_stats.values()),
                trajectory=[most_common_cmd],
                source="global_freq",
                is_cold_start=True,
                depth=0,
            )

        default_safe = ["status", "help", "check"]
        return Prediction(
            command=default_safe[0],
            confidence=0.3,
            trajectory=[default_safe[0]],
            source="fallback",
            is_cold_start=True,
            depth=0,
        )

    def _fallback_to_global_frequency(self, last_cmd: str) -> Prediction:
        """Fallback when trajectory prediction fails."""
        if not self._global_stats:
            return self._handle_cold_start(is_empty=True)

        most_common = max(self._global_stats, key=self._global_stats.get)
        confidence = self._global_stats[most_common] / sum(self._global_stats.values())

        return Prediction(
            command=most_common,
            confidence=confidence,
            trajectory=[most_common],
            source="global_freq",
            is_cold_start=False,
            depth=0,
        )

    def _get_recent_commands(self, limit: int) -> list[str]:
        """Fetch recent command sequence from event log."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT payload FROM events WHERE type = 'user_command' ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            )
            rows = cursor.fetchall()
            conn.close()

            return [json.loads(row[0])["query"] for row in reversed(rows)]
        except FileNotFoundError:
            logger.warning(f"[IntentPredictor] Database not found: {self.db_path}")
            return []
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"[IntentPredictor] Failed to parse event payload: {e}")
            return []
        except Exception as e:
            logger.error(f"[IntentPredictor] Unexpected error fetching commands: {e}")
            return []


if __name__ == "__main__":
    predictor = IntentPredictor()
    prediction = predictor.predict_next_intent()
    print(f"Predicted next intent: {prediction}")
