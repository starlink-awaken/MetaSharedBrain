import hashlib
import json
import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

class GeneRegistry:
    """
    Registry for GENE fragments stored in HiveMemory (RFC-014).
    Supports grouping fragments into 'Capability Packs'.
    """
    def __init__(self, memory, key_manager=None, auditor=None):
        self.memory = memory
        self.km = key_manager
        self.auditor = auditor
        self._ensure_capability_metadata()

    # Default packs seeded once into SQLite on first run (RFC-012 migration).
    # All subsequent mutations go through add_capability_pack / remove_capability_pack.
    _DEFAULT_PACKS: dict[str, dict] = {
        "Architect_Hardener": {
            "name": "Architect Hardener",
            "description": "Core GENE fragments for architect-level hardening and security review.",
            "gene_ids": ["Architect", "Security_Base"],
        },
        "Security_Auditor": {
            "name": "Security Auditor",
            "description": "L0 compliance rules and audit-core fragments for governance agents.",
            "gene_ids": ["L0_Rules", "Audit_Core"],
        },
        "Speed_Optimizer": {
            "name": "Speed Optimizer",
            "description": "Vector cache and SQLite-logic fragments for performance-critical agents.",
            "gene_ids": ["Vector_Cache", "SQLite_Logic"],
        },
    }

    def _ensure_capability_metadata(self) -> None:
        """Ensure capability_packs table exists and is seeded with defaults (RFC-012)."""
        self.memory.execute_write("""
            CREATE TABLE IF NOT EXISTS capability_packs (
                pack_id     TEXT NOT NULL,
                gene_id     TEXT NOT NULL,
                name        TEXT,
                description TEXT,
                PRIMARY KEY (pack_id, gene_id)
            )
        """)
        # Migrate: add name/description columns if schema is old (pre-RFC-012 upgrade)
        existing_cols = {
            r["name"]
            for r in self.memory.execute_read("PRAGMA table_info(capability_packs)")
        }
        if "name" not in existing_cols:
            self.memory.execute_write("ALTER TABLE capability_packs ADD COLUMN name TEXT")
        if "description" not in existing_cols:
            self.memory.execute_write("ALTER TABLE capability_packs ADD COLUMN description TEXT")

        existing = self.memory.execute_read("SELECT COUNT(*) as cnt FROM capability_packs")
        if not existing or existing[0]["cnt"] == 0:
            for pack_id, meta in self._DEFAULT_PACKS.items():
                for gene_id in meta["gene_ids"]:
                    self.memory.execute_write(
                        "INSERT OR IGNORE INTO capability_packs "
                        "(pack_id, gene_id, name, description) VALUES (?, ?, ?, ?)",
                        (pack_id, gene_id, meta["name"], meta["description"]),
                    )

    # ------------------------------------------------------------------
    # Capability Pack management API
    # ------------------------------------------------------------------

    def add_capability_pack(
        self,
        pack_id: str,
        gene_ids: list[str],
        name: str | None = None,
        description: str | None = None,
    ) -> None:
        """Register a new capability pack (or extend an existing one) in SQLite.

        Args:
            pack_id: Unique identifier for the pack.
            gene_ids: List of gene IDs to include.
            name: Human-readable pack name.
            description: Short description of the pack's purpose.
        """
        for gene_id in gene_ids:
            self.memory.execute_write(
                "INSERT OR IGNORE INTO capability_packs "
                "(pack_id, gene_id, name, description) VALUES (?, ?, ?, ?)",
                (pack_id, gene_id, name, description),
            )
        logger.info("Capability pack '%s' registered with %d genes.", pack_id, len(gene_ids))

    def remove_capability_pack(self, pack_id: str) -> int:
        """Remove all entries for a capability pack from SQLite.

        Returns:
            Number of gene-pack rows deleted.
        """
        rows_before = self.memory.execute_read(
            "SELECT COUNT(*) as cnt FROM capability_packs WHERE pack_id = ?", (pack_id,)
        )
        count = rows_before[0]["cnt"] if rows_before else 0
        self.memory.execute_write(
            "DELETE FROM capability_packs WHERE pack_id = ?", (pack_id,)
        )
        logger.info("Capability pack '%s' removed (%d rows).", pack_id, count)
        return count

    def list_capability_packs(self) -> list[dict]:
        """Return all registered capability packs with their gene lists.

        Returns:
            List of dicts: {pack_id, name, description, gene_ids: [...]}.
        """
        rows = self.memory.execute_read(
            "SELECT pack_id, name, description, gene_id FROM capability_packs "
            "ORDER BY pack_id, gene_id"
        )
        packs: dict[str, dict] = {}
        for r in rows:
            pid = r["pack_id"]
            if pid not in packs:
                packs[pid] = {
                    "pack_id": pid,
                    "name": r.get("name"),
                    "description": r.get("description"),
                    "gene_ids": [],
                }
            packs[pid]["gene_ids"].append(r["gene_id"])
        return list(packs.values())

    def get_pack_genes(self, pack_id: str) -> list[str]:
        """返回能力包包含的 gene_id 列表 (从 capability_packs 表查询)."""
        rows = self.memory.execute_read(
            "SELECT gene_id FROM capability_packs WHERE pack_id = ?", (pack_id,)
        )
        return [r["gene_id"] for r in rows]

    def load_capability_pack(self, pack_id: str, agent_id: str = "unknown") -> list[dict]:
        """
        批量加载并验证一个能力包中的所有基因片段.
        """
        gene_ids = self.get_pack_genes(pack_id)
        all_fragments = []
        for g_id in gene_ids:
            all_fragments.extend(self.load_fragments(g_id, agent_id))
        return all_fragments

    def load_fragments(self, gene_id: str, agent_id: str = "unknown") -> list[dict]:
        """
        Loads fragments for a specific GENE and verifies signatures.
        RFC-015: Now joins with 'genes' to identify authors.
        """
        query = """
            SELECT gf.*, g.author
            FROM gene_fragments gf
            JOIN genes g ON gf.gene_id = g.gene_id
            WHERE gf.gene_id = ?
            ORDER BY gf.priority DESC
        """
        fragments = self.memory.execute_read(query, (gene_id,))

        verified_fragments = []
        for frag in fragments:
            content = frag["content"]
            signature = frag["signature"]

            if self.km and signature:
                if not self.km.verify_fragment(content, signature):
                    logger.error(f"GENE Fragment Tamper Detected! Gene={gene_id}, Fragment={frag['id']}")
                    if self.auditor:
                        self.auditor.trigger_cognitive_lock(agent_id, f"Tamper in Gene {gene_id}")
                    continue # Skip tampered fragment

            verified_fragments.append(frag)

        return verified_fragments

class ProGeneAssembler:
    """
    Multi-stage Dynamic Prompt Assembler (RFC-014).
    Implements Intent Penetration and Synaptic Plasticity.
    """
    def __init__(self, registry: GeneRegistry, synapse_engine=None):
        self.registry = registry
        self.synapse = synapse_engine

    def assemble_pro_prompt(
        self,
        role_class: str,
        agent_id: str,
        task_context: str,
        global_synapse_context: str | None = None
    ) -> str:
        """
        Assembles a high-density Pro-GENE prompt with global context and royalty tracing.
        """
        # 1. Load Logic Scaffolding fragments
        fragments = self.registry.load_fragments(role_class, agent_id)

        logic_blocks = []
        authors = set()
        for frag in fragments:
            logic_blocks.append(f"[{frag['fragment_key'].upper()}]\n{frag['content']}")
            if frag.get("author"):
                authors.add(frag["author"])

        scaffolding = "\n\n".join(logic_blocks)
        royalty_info = f"Legacy Authors: {', '.join(authors)}" if authors else "No legacy authors identified."

        # 2. Dynamic Context Tracing (RFC-014)
        if not global_synapse_context and self.synapse:
            # Attempt to pull relevant nodes from Synapse based on task_context keywords
            try:
                # Use simple keyword matching for Synapse search
                search_data = self.synapse.search_knowledge(task_context)
                search_results = search_data.get("results", [])
                if search_results:
                    # search_results item is a dict: {'path': ..., 'score': ..., 'title': ...}
                    context_nodes = [f"{r.get('title', 'Unknown')} ({r.get('path', 'Unknown')})" for r in search_results[:3]]
                    global_synapse_context = " | ".join(context_nodes)
            except Exception as e:
                logger.warning(f"Synapse context tracing failed: {e}")

        # 3. Construct Pro-GENE Schema
        return f"""
[SYSTEM_PROMPT: PRO-GENE v1.0]
Role: {role_class}
Agent_ID: {agent_id}

[INTENT_PENETRATION_CONTEXT]
Current_Task: {task_context}
Global_Synapse: {global_synapse_context or "No global context available."}
{royalty_info}

[LOGIC_SCAFFOLDING]
{scaffolding}

[VERIFICATION_PROTOCOL]
1. Intent_Deconstruction: Split goal into 10-pillar primitives.
2. Boundary_Check: Verify L0-L2 compliance before action.
3. Post_Audit: Verify result against SOUL.md aesthetics.

[CONFLICT_RESOLUTION]
Hard Logic fragments (priority > 10) override all soft traits.
"""

class IntentParsingEngine:
    """
    Analyzes user query and deconstructs it into 10-pillar primitives (RFC-014).
    """
    @staticmethod
    def deconstruct_intent(query: str, global_context: str = "") -> dict:
        """
        Simulates intent penetration. Analyzes semantic and path-based risks.
        """
        query_l = query.lower()

        # 1. Action-based Risk
        high_impact_actions = any(w in query_l for w in ["refactor", "delete", "rewrite", "modify", "remove", "wipe", "format"])

        # 2. Path-based Risk (Targeting L0-L2)
        critical_paths = any(w in query_l for w in ["soul.md", "layermap", "governance", "standards", "rfc", "bulletin", "config"])

        # 3. Comprehensive Risk Level
        risk_level = "LOW"
        if high_impact_actions and critical_paths:
            risk_level = "CRITICAL"
        elif high_impact_actions or critical_paths:
            risk_level = "HIGH"

        return {
            "goal": query,
            "primitives": ["System_Modification", "Axiom_Check"] if risk_level == "CRITICAL" else ["Code_Change"] if risk_level == "HIGH" else ["Information_Retrieval"],
            "pillar_mapping": {
                "L0": "Axioms" if critical_paths else "None",
                "L2": "Governance" if "governance" in query_l or "rfc" in query_l else "None",
                "L4": "Support"
            },
            "risk_level": risk_level,
            "requires_ethics_gate": risk_level != "LOW"
        }

class GeneMaster:
    """
    Legacy 70/30 Hybrid Incubation (RFC-002) + Pro-GENE Bridge (RFC-014).

    RFC-016-B: ``synapse_engine`` is now lazily wired.  When not provided,
    GeneMaster auto-instantiates a :class:`SpreadingActivationEngine` backed
    by the local Matrix graph DB so that :class:`ProGeneAssembler` always has
    live Synapse-Matrix context available.
    """

    def __init__(self, synapse_engine=None) -> None:
        if synapse_engine is None:
            try:
                # Avoid hard-wiring a top-level import — matrix may not always
                # be on sys.path in legacy call-sites.
                from matrix.spreading_activation import SpreadingActivationEngine  # noqa: PLC0415
                synapse_engine = SpreadingActivationEngine()
                logger.debug("GeneMaster: auto-instantiated SpreadingActivationEngine")
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "GeneMaster: could not auto-instantiate SpreadingActivationEngine: %s", exc
                )
        self.synapse_engine = synapse_engine

    @staticmethod
    def calculate_entropy_seed(
        device_fingerprint: str, temporal_epoch_hash: str, user_core_value_vector: str
    ) -> str:
        """Calculate a stable entropy seed for an agent."""
        raw = f"{device_fingerprint}:{temporal_epoch_hash}:{user_core_value_vector}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def construct_hybrid_prompt(
        role_class: str,
        hard_logic: str,
        soft_traits: str,
        entropy_seed: str,
        residuals: list[str] | None = None,
    ) -> str:
        """Construct the legacy 70/30 hybrid prompt.

        Args:
            role_class: Agent role identifier.
            hard_logic: The 70% deterministic logic block.
            soft_traits: The 30% personality/style block.
            entropy_seed: SHA-256 entropy seed from calculate_entropy_seed().
            residuals: Optional list of inherited trait strings from load_residuals().
                       When provided, appended to the soft-traits section.
        """
        residual_block = ""
        if residuals:
            residual_block = "\n[INHERITED_RESIDUALS]\n" + "\n".join(
                f"- {t}" for t in residuals
            )
        return f"""
[SYSTEM_PROMPT]
Role: {role_class}
Entropy Seed: {entropy_seed}

[HARD_LOGIC_70_PERCENT]
{hard_logic}

[SOFT_TRAITS_30_PERCENT]
{soft_traits}{residual_block}

[CONFLICT_RESOLUTION]
If Hard Logic and Soft Traits conflict, Hard Logic ALWAYS overrides.
"""

    @staticmethod
    def load_residuals(db_path: str, role_class: str, limit: int = 3) -> list[str]:
        """Load most recent residual traits for a role class from role_residuals table.

        Args:
            db_path: Path to the SQLite database containing role_residuals.
            role_class: The agent role class to look up.
            limit: Maximum number of past rows to consider (default 3).

        Returns:
            List of trait strings from the most recent matching row, or [] if none.
        """
        conn = sqlite3.connect(db_path)
        rows = conn.execute(
            """
            SELECT traits FROM role_residuals
            WHERE role_class = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (role_class, limit),
        ).fetchall()
        conn.close()
        if not rows:
            return []
        return json.loads(rows[0][0])

    # ── RFC-018-C: IEU → GENE publishing ─────────────────────────────────────

    _GENE_LIBRARY_PATH = (
        Path(__file__).resolve().parents[3] / "07-memory/05-knowledge/gene_library.json"
    )

    def add_gene(self, triplet: dict) -> None:
        """Persist an IEU triplet as a GENE entry in the gene library.

        Appends *triplet* to ``07-memory/05-knowledge/gene_library.json``.
        Duplicate ``skill_id`` entries are silently skipped.

        Parameters
        ----------
        triplet:
            IEU triplet produced by
            :meth:`~skillforge.bio_pipeline.BioSkillForgePipeline._build_ieu_triplet`.

        Raises
        ------
        ValueError
            If *triplet* does not contain a ``skill_id`` key.
        """
        if "skill_id" not in triplet:
            raise ValueError("add_gene: triplet must contain 'skill_id'")

        self._GENE_LIBRARY_PATH.parent.mkdir(parents=True, exist_ok=True)

        library: list[dict] = []
        if self._GENE_LIBRARY_PATH.exists():
            with self._GENE_LIBRARY_PATH.open() as fh:
                library = json.load(fh)

        existing_ids = {g.get("skill_id") for g in library}
        if triplet["skill_id"] in existing_ids:
            logger.debug("add_gene: skill_id=%s already in library — skipping", triplet["skill_id"])
            return

        library.append(triplet)
        with self._GENE_LIBRARY_PATH.open("w") as fh:
            json.dump(library, fh, indent=2)

        logger.info("add_gene: registered GENE for skill_id=%s", triplet["skill_id"])
