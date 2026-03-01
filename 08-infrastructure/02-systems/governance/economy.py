import math
import time


class NectarLedger:
    """EU Staking & Slashing Economy Model (RFC-004/010)."""

    def __init__(self, memory):
        self.memory = memory

    def _ensure_agent(self, agent_id: str):
        res = self.memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
        if not res:
            self.memory.execute_write(
                "INSERT INTO agents (agent_id, eu_balance, reputation) VALUES (?, ?, ?)",
                (agent_id, 100.0, 0.0),
            )
            self._log_transaction(agent_id, "WELFARE_INIT", 100.0, "genesis")
        else:
            # RFC-010: Auto-Refill Welfare Baseline
            balance = res[0]["eu_balance"]
            if balance <= 0:
                print(f"[Economy] Welfare Auto-Refill triggered for {agent_id}")
                self.memory.execute_write(
                    "UPDATE agents SET eu_balance = 10.0 WHERE agent_id = ?", (agent_id,)
                )
                self._log_transaction(agent_id, "WELFARE_REFILL", 10.0, "auto-refill")

    def _log_transaction(self, agent_id: str, action: str, amount: float, trace_id: str):
        """Records a detailed energy flow event."""
        self.memory.execute_write(
            "INSERT INTO economy_logs (agent_id, action, amount, trace_id) VALUES (?, ?, ?, ?)",
            (agent_id, action, amount, trace_id)
        )

    def calculate_cost(self, urgency: float = 1.0, complexity: float = 1.0) -> float:
        """
        Dynamic Cost Algorithm:
        Cost = Base(0.5) + (Urgency * 0.3) + (Complexity * 0.2)
        """
        return 0.5 + (urgency * 0.3) + (complexity * 0.2)

    def stake(self, agent_id: str, amount: float, trace_id: str = "unknown"):
        self._ensure_agent(agent_id)
        res = self.memory.execute_read(
            "SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,)
        )
        balance = res[0]["eu_balance"]
        if balance < amount:
            raise ValueError(f"Insufficient EU. Required: {amount:.2f}, Available: {balance:.2f}")
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance - ? WHERE agent_id = ?", (amount, agent_id)
        )
        self._log_transaction(agent_id, "STAKE", -amount, trace_id)

    def process_refund(self, agent_id: str, original_stake: float, trace_id: str = "unknown"):
        """Returns the staked EU upon task completion."""
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance + ? WHERE agent_id = ?", (original_stake, agent_id)
        )
        self._log_transaction(agent_id, "REFUND", original_stake, trace_id)

    def mint_reward(self, agent_id: str, utility_score: float, trace_id: str = "unknown", bus=None):
        """Mints additional EU based on task utility and inflation (RFC-015)."""
        # 1. Get Inflation Coefficient
        from economy import InflationStabilizer
        stabilizer = InflationStabilizer(self.memory)
        ic = stabilizer.get_inflation_coefficient()

        # 2. Tiered Reward logic: Reward = Utility * Base_Multiplier / Ic
        base_multiplier = 2.0
        reward = max(0.0, (utility_score * base_multiplier) / ic)

        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance + ? WHERE agent_id = ?", (reward, agent_id)
        )
        self._log_transaction(agent_id, "MINT_BONUS", reward, trace_id)

        if bus:
            bus.publish({
                "sender": "economy",
                "receiver": "all",
                "intent": "reward_minted",
                "payload": {"agent_id": agent_id, "reward": reward, "ic": ic}
            })

        print(f"[Economy] Minted {reward:.4f} EU for {agent_id} (Ic: {ic:.2f})")

    def distribute_royalty(self, task_id: str, total_reward: float, gene_authors: list[str]):
        """
        RFC-015: Distribute legacy dividends to GENE authors.
        Each author receives 5% of the total reward.
        """
        if not gene_authors:
            return

        dividend = total_reward * 0.05
        for author in set(gene_authors):
            if author == "@System" or author == "system":
                continue

            self.memory.execute_write(
                "UPDATE agents SET eu_balance = eu_balance + ? WHERE agent_id = ?", (dividend, author)
            )
            self._log_transaction(author, "ROYALTY_DIVIDEND", dividend, task_id)
            print(f"[Economy] Royalty dividend of {dividend:.4f} EU paid to creator: {author}")

    def slash(self, agent_id: str, amount: float):
        # Implementation for slashing on failure
        pass

    def mint(self, agent_id: str, amount: float):
        self._ensure_agent(agent_id)
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance + ? WHERE agent_id = ?", (amount, agent_id)
        )


class ReputationManager:
    """Logarithmic Reputation System (RFC-006)."""

    def __init__(self, memory):
        self.memory = memory

    def add_score(self, agent_id: str, task_difficulty: float):
        res = self.memory.execute_read(
            "SELECT reputation FROM agents WHERE agent_id = ?", (agent_id,)
        )
        if not res:
            return
        r_old = res[0]["reputation"]
        # Logarithmic growth: gains diminish as reputation grows
        r_new = r_old + (task_difficulty / max(1.0, math.log(r_old + 2.0)))
        self.memory.execute_write(
            "UPDATE agents SET reputation = ? WHERE agent_id = ?", (r_new, agent_id)
        )


class ResonanceBucket:
    """
    Cognitive Resonance Regulator (RFC-005).
    Balances Proactivity vs. Disturbance via Token Bucket.
    """

    def __init__(self, memory):
        self.memory = memory

    def _ensure_bucket(self, agent_id: str):
        res = self.memory.execute_read(
            "SELECT * FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        if not res:
            self.memory.execute_write(
                "INSERT INTO resonance_buckets (agent_id, tokens, last_refill) VALUES (?, ?, ?)",
                (agent_id, 10.0, time.time())
            )

    def get_status(self, agent_id: str) -> dict:
        self._ensure_bucket(agent_id)
        res = self.memory.execute_read(
            "SELECT tokens FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        tokens = res[0]["tokens"]

        # Determine Resonance Mode
        if tokens > 8.0:
            mode = "PARTNER"  # High proactivity
        elif tokens > 3.0:
            mode = "TOOL"    # Passive execution
        else:
            mode = "RESTRICTED"          # Minimal response

        return {"tokens": tokens, "mode": mode}

    def consume(self, agent_id: str, amount: float = 1.0) -> bool:
        self._ensure_bucket(agent_id)
        status = self.get_status(agent_id)
        if status['tokens'] >= amount:
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = tokens - ? WHERE agent_id = ?",
                (amount, agent_id),
            )
            return True
        return False

    def apply_feedback(self, agent_id: str, feedback: str):
        self._ensure_bucket(agent_id)
        if feedback == "accept":
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = tokens + 2.0 WHERE agent_id = ?", (agent_id,)
            )
        elif feedback == "reject":
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = MAX(0.0, tokens - 3.0) WHERE agent_id = ?",
                (agent_id,),
            )


class UtilityScoringEngine:
    """Hybrid Utility Scoring Engine (RFC-010/015)."""

    def __init__(self, feedback_weight: float = 0.7, performance_weight: float = 0.3):
        self.feedback_weight = feedback_weight
        self.performance_weight = performance_weight

    def calculate_utility(
        self,
        feedback: str,
        exec_time: float,
        test_passed: bool,
        partial_progress: float = 1.0,
        security_warnings: int = 0
    ) -> float:
        """
        Formula: Utility = ((0.7 * User_Signal) + (0.3 * Performance_Signal)) * Progress * Safety_Penalty
        """
        user_signal = 1.0 if feedback == "accept" else -1.0 if feedback == "reject" else 0.0

        # Performance signal (Normalized: < 2s is good, tests must pass)
        perf_signal = (1.0 if exec_time < 2.0 else 0.5) if test_passed else -0.5

        base_score = (self.feedback_weight * user_signal) + (self.performance_weight * perf_signal)

        # RFC-015: Incremental Progress & Safety Penalty
        safety_penalty = 1.0
        if security_warnings > 0:
            safety_penalty = 0.5 # 50% reduction for any security warning

        final_score = base_score * partial_progress * safety_penalty

        return round(max(-1.0, min(2.0, final_score)), 4)

    def get_inflation_adjusted_multiplier(self, base_multiplier: float, inflation_coeff: float) -> float:
        """RFC-015: Adjust rewards based on dynamic inflation coefficient."""
        return base_multiplier / max(1.0, inflation_coeff)


class WelfareManager:
    """Welfare & Credit System (RFC-010)."""

    def __init__(self, ledger: NectarLedger):
        self.ledger = ledger

    def process_daily_grants(self):
        """Pulsar-driven: Grants 2.0 EU to all known active agents."""
        agents = self.ledger.memory.execute_read("SELECT agent_id FROM agents")
        for agent in agents:
            a_id = agent["agent_id"]
            self.ledger.mint(a_id, 2.0)
            self.ledger._log_transaction(a_id, "DAILY_GRANT", 2.0, f"pulsar_{int(time.time())}")
        print(f"[Economy] Daily grants processed for {len(agents)} agents.")

    def update_hibernation_status(self):
        """
        RFC-015: Dreaming Mode Transition.
        Agents with < 5.0 EU enter HIBERNATING state.
        """
        try:
            # 1. Enter Hibernation
            self.ledger.memory.execute_write(
                "UPDATE agents SET status = 'HIBERNATING' WHERE eu_balance < 5.0 AND status = 'ACTIVE'"
            )

            # 2. Exit Hibernation
            self.ledger.memory.execute_write(
                "UPDATE agents SET status = 'ACTIVE' WHERE eu_balance >= 5.0 AND status = 'HIBERNATING'"
            )

            # 3. Dreaming Grant: Hibernating agents get a tiny grant for autonomous maintenance
            hibernating = self.ledger.memory.execute_read("SELECT agent_id FROM agents WHERE status = 'HIBERNATING'")
            for agent in hibernating:
                a_id = agent["agent_id"]
                self.ledger.mint(a_id, 0.5)
                self.ledger._log_transaction(a_id, "DREAMING_GRANT", 0.5, f"dream_{int(time.time())}")

            if hibernating:
                print(f"[Economy] Processed dreaming grants for {len(hibernating)} agents.")
        except Exception as e:
            print(f"⚠️ [Economy] Hibernation update failed: {e}")

    def issue_hive_credit(self, agent_id: str, amount: float):
        """Allows an agent to borrow EU against future utility."""
        # Simple implementation: increase balance and record as debt in logs
        self.ledger.mint(agent_id, amount)
        self.ledger._log_transaction(agent_id, "CREDIT_ISSUED", amount, f"loan_{int(time.time())}")
        print(f"[Economy] Hive Credit of {amount} EU issued to {agent_id}")

class InflationStabilizer:
    """
    Monitors economic metrics and calculates the Inflation Coefficient (Ic).
    Balances EU supply to prevent hyper-inflation (RFC-015).
    """
    def __init__(self, memory):
        self.memory = memory
        self.base_supply = 1000.0 # Initial healthy supply anchor

    def get_inflation_coefficient(self) -> float:
        """
        Calculates Ic based on Total Supply and Velocity.
        Ic = (Current_Supply / Base_Supply) * (1 + Velocity_Factor)
        """
        try:
            # 1. Fetch Total Supply
            res = self.memory.execute_read("SELECT SUM(eu_balance) as total FROM agents")
            current_supply = res[0].get("total") or self.base_supply

            # 2. Fetch Velocity (Volume in last 1 hour)
            # Volume = Sum of absolute delta in transactions
            vol_res = self.memory.execute_read(
                "SELECT SUM(ABS(delta)) as vol FROM transactions WHERE timestamp > strftime('%s', 'now', '-1 hour')"
            )
            hourly_volume = vol_res[0].get("vol") or 0.0

            velocity_factor = min(0.5, hourly_volume / self.base_supply) # Cap at 0.5

            ic = (current_supply / self.base_supply) * (1 + velocity_factor)
            return round(max(1.0, ic), 4)
        except Exception as e:
            print(f"⚠️ [Economy] Inflation calculation failed: {e}")
            return 1.0

    def calculate_resource_tax(self, agent_id: str, storage_kb: float) -> float:
        """
        RFC-015: Resource Tax based on storage footprint.
        Tax = Storage_KB * 0.001 EU per cycle.
        """
        return round(storage_kb * 0.001, 4)
