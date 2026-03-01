import os
import sqlite3


class EnergyLedger:
    """
    RFC-008 Implementation: Energy Ledger & Resource Marketplace Core.
    Manages Energy Units (EU) for Agents to ensure economic sustainability.
    """

    def __init__(self, db_path: str = "07-memory/02-state/energy_ledger.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initializes the energy accounts and transaction tables."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS wallets (
                    agent_id TEXT PRIMARY KEY,
                    balance REAL DEFAULT 1000.0,
                    last_topup TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    agent_id TEXT,
                    amount REAL,
                    type TEXT,
                    description TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Initialize core wallets
            for agent in ["@Prime", "@Worker-Antigravity", "pulsar-agent", "governance-agent"]:
                conn.execute(
                    "INSERT OR IGNORE INTO wallets (agent_id, balance) VALUES (?, 5000.0)", (agent,)
                )
            conn.commit()

    def charge(self, agent_id: str, amount: float, reason: str) -> bool:
        """Deducts EU from an agent's wallet."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM wallets WHERE agent_id = ?", (agent_id,))
            row = cursor.fetchone()

            if not row or row[0] < amount:
                return False

            new_balance = row[0] - amount
            cursor.execute(
                "UPDATE wallets SET balance = ? WHERE agent_id = ?", (new_balance, agent_id)
            )
            cursor.execute(
                "INSERT INTO transactions (agent_id, amount, type, description) VALUES (?, ?, 'DEBIT', ?)",
                (agent_id, -amount, reason),
            )
            conn.commit()
            return True

    def apply_rebate(self, agent_id: str, amount: float, reason: str):
        """Adds EU to an agent's wallet (e.g. for high taste score)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM wallets WHERE agent_id = ?", (agent_id,))
            row = cursor.fetchone()

            current_balance = row[0] if row else 0.0
            new_balance = current_balance + amount

            cursor.execute(
                "INSERT OR REPLACE INTO wallets (agent_id, balance) VALUES (?, ?)",
                (agent_id, new_balance),
            )
            cursor.execute(
                "INSERT INTO transactions (agent_id, amount, type, description) VALUES (?, ?, 'REBATE', ?)",
                (agent_id, amount, reason),
            )
            conn.commit()
            print(f"💰 [Ledger] Applied {amount} EU rebate to {agent_id}: {reason}")

    def get_balance(self, agent_id: str) -> float:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT balance FROM wallets WHERE agent_id = ?", (agent_id,)
            ).fetchone()
            return row[0] if row else 0.0


class BiddingEngine:
    """Handles task bidding based on ROI (Coherence Gain / EU Cost)."""

    def __init__(self, ledger: EnergyLedger):
        self.ledger = ledger

    def evaluate_bid(self, agent_id: str, bid_amount: float, expected_gain: float) -> float:
        """Calculates Bid Score. Higher score wins."""
        if self.ledger.get_balance(agent_id) < bid_amount:
            return 0.0
        # ROI = Expected Coherence Gain per EU
        return expected_gain / max(bid_amount, 0.01)
