import json
import math
import os
import random
import warnings


class SkillDistiller:
    """
    RFC-009 Completion: SKILLRL - Skill Experience Distiller (L3).
    Implements experience-based pruning of the Skill Registry.
    Differentiates success/failure patterns to refine system intelligence.
    """

    def __init__(
        self, registry_path: str = "08-infrastructure/02-systems/skillforge/registry/community"
    ):
        self.registry_path = registry_path
        self.stats_file = "08-infrastructure/02-systems/skillforge/skill_stats.json"
        self._load_stats()

    def _load_stats(self):
        if os.path.exists(self.stats_file):
            with open(self.stats_file) as f:
                self.stats = json.load(f)
        else:
            self.stats = {}

    def log_execution(self, skill_id: str, success: bool, coherence_gain: float):
        """Updates skill performance metrics."""
        if skill_id not in self.stats:
            self.stats[skill_id] = {"success": 0, "fail": 0, "total": 0, "avg_gain": 0.0}

        s = self.stats[skill_id]
        s["total"] += 1
        if success:
            s["success"] += 1
            # Weighted average for gain
            s["avg_gain"] = (s["avg_gain"] * (s["success"] - 1) + coherence_gain) / s["success"]
        else:
            s["fail"] += 1

        self._save_stats()

    def prune_low_performers(self, threshold: float = 0.3):
        """Identifies and marks low-efficiency skills for removal.

        .. deprecated::
            RFC-018-B supersedes threshold pruning with ε-greedy / UCB1
            selection.  Use :meth:`epsilon_greedy_selection` or
            :meth:`ucb1_selection` to let the RL algorithm naturally
            de-prioritise low-performers through exploration/exploitation
            trade-offs rather than hard deletion.  This method is kept for
            backward compatibility but may be removed in a future RFC.
        """
        warnings.warn(
            "prune_low_performers is superseded by epsilon_greedy_selection / "
            "ucb1_selection (RFC-018-B).  It will be removed in a future release.",
            DeprecationWarning,
            stacklevel=2,
        )
        candidates = []
        for skill_id, data in self.stats.items():
            if data["total"] > 5:  # Sample size check
                reliability = data["success"] / data["total"]
                if reliability < threshold:
                    candidates.append(skill_id)
                    print(
                        f"🗑️ [SKILLRL] Flagging low-performer: {skill_id} (Reliability: {reliability:.2f})"
                    )
        return candidates

    # ── RFC-018-B: ε-greedy and UCB1 selection ───────────────────────────────

    def epsilon_greedy_selection(
        self, skills: list[str], epsilon: float = 0.1
    ) -> str:
        """Select a skill using the ε-greedy bandit policy.

        With probability *epsilon* the agent **explores** by choosing a
        uniformly random skill.  With probability ``1 - epsilon`` the agent
        **exploits** by choosing the skill with the highest reliability score
        (``success / total``).  Skills with no recorded executions are treated
        as having a reliability of 0.5 (optimistic uninformative prior).

        Parameters
        ----------
        skills:
            Non-empty list of skill identifiers to choose from.
        epsilon:
            Exploration probability in [0, 1].  Defaults to 0.1 (10 % random).

        Returns
        -------
        str
            The chosen skill identifier.

        Raises
        ------
        ValueError
            If *skills* is empty.

        Example
        -------
        >>> distiller.epsilon_greedy_selection(["skill_a", "skill_b"], epsilon=0.2)
        'skill_a'
        """
        if not skills:
            raise ValueError("epsilon_greedy_selection: skills list must be non-empty.")

        if random.random() < epsilon:
            # Explore — uniform random pick
            chosen = random.choice(skills)
            print(f"🔍 [SKILLRL] ε-explore → {chosen}")
            return chosen

        # Exploit — pick highest reliability
        def _reliability(skill_id: str) -> float:
            data = self.stats.get(skill_id)
            if not data or data["total"] == 0:
                return 0.5  # optimistic uninformative prior
            return data["success"] / data["total"]

        chosen = max(skills, key=_reliability)
        print(
            f"🎯 [SKILLRL] ε-exploit → {chosen} "
            f"(reliability={_reliability(chosen):.2f})"
        )
        return chosen

    def ucb1_selection(
        self, skills: list[str], counts: dict[str, int], total_rounds: int
    ) -> str:
        """Select a skill using the UCB1 (Upper Confidence Bound) algorithm.

        UCB1 balances exploration and exploitation by adding a confidence
        bonus to each skill's estimated value::

            UCB1(i) = x̄_i + sqrt(2 * ln(N) / n_i)

        where *x̄_i* is the mean coherence gain for skill *i*, *N* is the
        total number of rounds played, and *n_i* is the number of times
        skill *i* has been selected.  Skills never selected (``n_i == 0``)
        are always prioritised (``UCB1 = +inf``).

        Parameters
        ----------
        skills:
            Non-empty list of skill identifiers to choose from.
        counts:
            Mapping ``{skill_id: times_selected}``.  Missing keys are
            treated as 0.
        total_rounds:
            Total number of selection rounds so far (``N``).

        Returns
        -------
        str
            The chosen skill identifier.

        Raises
        ------
        ValueError
            If *skills* is empty or *total_rounds* is negative.

        Example
        -------
        >>> counts = {"skill_a": 5, "skill_b": 2}
        >>> distiller.ucb1_selection(["skill_a", "skill_b"], counts, total_rounds=10)
        'skill_b'
        """
        if not skills:
            raise ValueError("ucb1_selection: skills list must be non-empty.")
        if total_rounds < 0:
            raise ValueError("ucb1_selection: total_rounds must be >= 0.")

        def _ucb1_score(skill_id: str) -> float:
            n_i = counts.get(skill_id, 0)
            if n_i == 0:
                return float("inf")  # Guarantee unexplored skills are tried first

            data = self.stats.get(skill_id)
            mean_gain = (data["avg_gain"] if data and data["total"] > 0 else 0.5)

            exploration_bonus = math.sqrt(2.0 * math.log(max(1, total_rounds)) / n_i)
            return mean_gain + exploration_bonus

        chosen = max(skills, key=_ucb1_score)
        score = _ucb1_score(chosen)
        print(
            f"📈 [SKILLRL] UCB1 → {chosen} "
            f"(score={score:.4f}, n={counts.get(chosen, 0)}, N={total_rounds})"
        )
        return chosen

    def get_top_skills(self, n: int = 3) -> list[dict]:
        """Return the top *n* skills ranked by quality score.

        Quality score is defined as the weighted product of reliability
        (``success / total``) and mean coherence gain (``avg_gain``).
        Skills with no recorded executions receive a score of 0.

        Parameters
        ----------
        n:
            Number of top skills to return.  Clamped to the total number
            of tracked skills.

        Returns
        -------
        list[dict]
            Each entry contains ``{"skill_id": str, "quality_score": float,
            **stats_fields}``, ordered from highest to lowest quality score.
        """
        scored = []
        for skill_id, data in self.stats.items():
            total = data.get("total", 0)
            if total == 0:
                quality = 0.0
            else:
                reliability = data["success"] / total
                avg_gain = data.get("avg_gain", 0.0)
                quality = reliability * (1.0 + avg_gain)
            scored.append({"skill_id": skill_id, "quality_score": quality, **data})

        scored.sort(key=lambda x: x["quality_score"], reverse=True)
        return scored[:max(0, n)]

    def _save_stats(self):
        with open(self.stats_file, "w") as f:
            json.dump(self.stats, f, indent=2)
