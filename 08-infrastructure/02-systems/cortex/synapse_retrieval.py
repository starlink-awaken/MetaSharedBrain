#!/usr/bin/env python3
"""
synapse_retrieval.py — Protocol-M hybrid retrieval engine.

Part of the Synapse v2 modular split (RFC-014 Phase 3-C).
Responsibilities:
  - BM25 + keyword-overlap hybrid scoring
  - Optional semantic (vector) search via SemanticSovereigntyEngine
  - Retrieval profile loading and task-to-profile matching
  - Search configuration loading
"""

import re
import sys
from collections import defaultdict

from synapse_config import (
    C_CYAN,
    C_GREEN,
    C_RESET,
    CONFIG_FILE,
    PROFILES_FILE,
    ROOT_DIR,
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Optional semantic engine (graceful degradation when unavailable)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

try:
    sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))
    from semantic_engine import SemanticSovereigntyEngine  # type: ignore[import]

    SEMANTIC_ENGINE = SemanticSovereigntyEngine(root_dir=ROOT_DIR)
except ImportError:
    SEMANTIC_ENGINE = None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration loader
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def load_search_config() -> dict:
    """Load hybrid search config from config.yaml."""
    defaults = {
        "hybrid_ratio": {"vector": 0.7, "bm25": 0.3},
        "rerank": True,
        "top_k": 10,
    }
    if not CONFIG_FILE.exists():
        return defaults

    content = CONFIG_FILE.read_text(encoding="utf-8")
    config: dict = {}
    for line in content.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        kv = re.match(r"(\w+):\s*(.+)", stripped)
        if kv:
            key, val = kv.group(1), kv.group(2).strip().strip('"')
            if val.replace(".", "", 1).isdigit():
                config[key] = float(val) if "." in val else int(val)
            elif val.lower() in ("true", "false"):
                config[key] = val.lower() == "true"
            else:
                config[key] = val

    return {
        "hybrid_ratio": {
            "vector": config.get("vector", defaults["hybrid_ratio"]["vector"]),
            "bm25": config.get("bm25", defaults["hybrid_ratio"]["bm25"]),
        },
        "rerank": config.get("rerank", defaults["rerank"]),
        "top_k": config.get("top_k", defaults["top_k"]),
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Scoring functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def bm25_score(
    query_terms: list, doc_terms: list, avg_dl: float, k1: float = 1.5, b: float = 0.75
) -> float:
    """BM25 scoring for a single document."""
    score = 0.0
    dl = len(doc_terms)
    term_freq: dict = defaultdict(int)
    for t in doc_terms:
        term_freq[t] += 1

    for qt in query_terms:
        tf = term_freq.get(qt, 0)
        if tf == 0:
            continue
        numerator = tf * (k1 + 1)
        denominator = tf + k1 * (1 - b + b * (dl / max(avg_dl, 1)))
        score += numerator / denominator
    return score


def keyword_overlap_score(query_terms: list, doc_terms: list) -> float:
    """Simple vector-like similarity via keyword overlap (Jaccard-inspired)."""
    if not query_terms or not doc_terms:
        return 0.0
    q_set = set(query_terms)
    d_set = set(doc_terms)
    intersection = len(q_set & d_set)
    union = len(q_set | d_set)
    return intersection / max(union, 1)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Vector sync
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def sync_vectors(nodes: dict) -> None:
    """RFC-028: SQLite-optimized incremental sync."""
    if not SEMANTIC_ENGINE:
        return

    print(f"       {C_CYAN}Syncing structured memory for {len(nodes)} nodes...{C_RESET}")
    count = 0
    for path, node in nodes.items():
        title = node.get("title", "")
        content = f"{title} {path}"
        # RFC-028: Pass path for accurate SQLite incremental check
        SEMANTIC_ENGINE.get_embedding(content, path=path)
        count += 1
        if count % 100 == 0:
            print(f"       Indexed {count}/{len(nodes)} nodes...")

    print(f"       {C_GREEN}Structured memory sync complete.{C_RESET}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Hybrid retrieval
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def hybrid_retrieve(query: str, nodes: dict, edges: list, config: dict) -> list:
    """Protocol-M hybrid retrieval: Optimized via RFC-028 SQLite Vector Memory."""
    query_terms = [t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", query) if len(t) > 1]
    if not query_terms:
        return []

    vector_weight = config["hybrid_ratio"]["vector"]
    bm25_weight = config["hybrid_ratio"]["bm25"]
    top_k = config.get("top_k", 10)

    # 1. Fetch query vector
    query_vec: list = []
    if SEMANTIC_ENGINE:
        query_vec = SEMANTIC_ENGINE.get_embedding(query, use_cache=True)

    # 2. RFC-028: Batch Load all cached vectors from SQLite
    all_vectors: dict = {}
    if SEMANTIC_ENGINE and query_vec:
        all_vectors = SEMANTIC_ENGINE.load_all_vectors()

    all_docs: dict = {}
    for path, node in nodes.items():
        title = node.get("title", "")
        title_terms = [
            t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", title) if len(t) > 1
        ]
        path_terms = [t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", path) if len(t) > 1]
        doc_terms = title_terms + path_terms
        all_docs[path] = {
            "terms": doc_terms,
            "title": title,
            "node": node,
        }

    avg_dl = sum(len(d["terms"]) for d in all_docs.values()) / max(len(all_docs), 1)

    scored = []
    for path, doc in all_docs.items():
        # 1. BM25 Score
        bm25_s = bm25_score(query_terms, doc["terms"], avg_dl)

        # 2. Vector Score (True Semantic)
        vector_s = 0.0
        if query_vec and path in all_vectors:
            vector_s = SEMANTIC_ENGINE.cosine_similarity(query_vec, all_vectors[path])
        else:
            # Fallback to keyword overlap if no vector exists yet
            vector_s = keyword_overlap_score(query_terms, doc["terms"])

        combined = bm25_weight * bm25_s + vector_weight * vector_s

        # Layer boost: higher layers get priority
        layer = doc["node"].get("layer", "L4")
        layer_boost = {
            "L-2": 1.5,
            "L-1": 1.4,
            "L0": 1.3,
            "L1": 1.2,
            "L2": 1.1,
            "L3": 1.0,
            "L4": 0.9,
        }
        combined *= layer_boost.get(layer, 1.0)

        # Connectivity boost
        in_deg = doc["node"].get("in_degree", 0)
        if in_deg > 5:
            combined *= 1.1

        if combined > 0:
            scored.append((path, combined, doc["node"]))

    scored.sort(key=lambda x: x[1], reverse=True)

    if config.get("rerank", False) and len(scored) > top_k:
        top_candidates = scored[: top_k * 2]
        for i, (path, score, node) in enumerate(top_candidates):
            connected_in_top = sum(
                1
                for e in edges
                if (e["source"] == path or e["target"] == path)
                and any(
                    p == e["source"] or p == e["target"] for p, _, _ in top_candidates[:top_k]
                )
            )
            top_candidates[i] = (path, score * (1 + connected_in_top * 0.05), node)
        top_candidates.sort(key=lambda x: x[1], reverse=True)
        scored = top_candidates

    return scored[:top_k]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Retrieval profiles
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def load_retrieval_profiles() -> dict:
    """Load retrieval profiles from YAML (simple parser)."""
    if not PROFILES_FILE.exists():
        return {}

    content = PROFILES_FILE.read_text(encoding="utf-8")
    profiles: dict = {}
    current_profile = None
    current_list_key = None

    for line in content.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        profile_match = re.match(r"^  (\w+):\s*$", line)
        if profile_match and not line.startswith("    "):
            current_profile = profile_match.group(1)
            profiles[current_profile] = {
                "description": "",
                "trigger": "",
                "must_read": [],
                "should_read": [],
                "context": [],
                "layer_focus": "",
            }
            current_list_key = None
            continue

        if not current_profile:
            continue

        kv_match = re.match(r'^    (\w+):\s*"?([^"]*)"?\s*$', line)
        if kv_match:
            key, value = kv_match.group(1), kv_match.group(2).strip()
            if key in ("must_read", "should_read", "context"):
                current_list_key = key
                if value and value != "":
                    profiles[current_profile][key] = [value]
                continue
            else:
                current_list_key = None
                profiles[current_profile][key] = value
                continue

        list_match = re.match(r"^\s+-\s+(.+)$", line)
        if list_match and current_list_key and current_profile:
            value = list_match.group(1).strip().strip('"').strip("'")
            if "  #" in value:
                value = value.split("  #")[0].strip()
            profiles[current_profile][current_list_key].append(value)

    return profiles


def retrieve_for_task(task_desc: str, profiles: dict) -> dict:
    """Match a task description to the best retrieval profile."""
    task_lower = task_desc.lower()
    best_match = None
    best_score = 0

    for name, profile in profiles.items():
        score = 0
        trigger = profile.get("trigger", "").lower()

        if not trigger:
            continue

        keywords = [kw.strip() for kw in trigger.split(",")]
        for kw in keywords:
            if kw and kw in task_lower:
                score += 10
            elif kw:
                for word in kw.split():
                    if word in task_lower:
                        score += 3

        if score > best_score:
            best_score = score
            best_match = name

    if best_match:
        return {"profile": best_match, "score": best_score, **profiles[best_match]}
    else:
        return {
            "profile": "cold_start",
            "score": 0,
            **profiles.get(
                "cold_start",
                {
                    "description": "Default fallback",
                    "must_read": ["SOUL.md"],
                    "should_read": [],
                    "context": [],
                },
            ),
        }


# Expose BRAIN_DIR for callers that import it transitively — avoids re-exporting
# the same constant from multiple modules.
__all__ = [
    "SEMANTIC_ENGINE",
    "load_search_config",
    "bm25_score",
    "keyword_overlap_score",
    "sync_vectors",
    "hybrid_retrieve",
    "load_retrieval_profiles",
    "retrieve_for_task",
]
