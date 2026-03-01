#!/usr/bin/env python3
"""
synapse.py — Backward-compatible re-export shim (RFC-014 Phase 3-C).

All symbols are still importable as:
    from synapse import SynapseEngine, build_graph, NodeType, ...

The actual implementations live in:
    synapse_config.py   — constants, regex, colours
    synapse_graph.py    — layer mapping, scanning, graph building
    synapse_analysis.py — analysis algorithms, output generators
    synapse_retrieval.py — hybrid retrieval engine
    synapse_engine.py   — public API, SynapseEngine class, CLI

DO NOT add logic here.  This file is purely a re-export facade.
"""

# ── config / constants ───────────────────────────────────────────────────────
# ── analysis + output generators ─────────────────────────────────────────────
from synapse_analysis import (  # noqa: F401
    find_hotspots,
    find_islands,
    find_layer_violations,
    generate_graph_json,
    generate_graph_md,
    generate_health_md,
    generate_mermaid,
    generate_meta_json,
)
from synapse_config import (  # noqa: F401
    ANCHOR_REGEX,
    BACKTICK_PATH_REGEX,
    BRAIN_DIR,
    C_BLUE,
    C_BOLD,
    C_CYAN,
    C_DIM,
    C_GREEN,
    C_RED,
    C_RESET,
    C_YELLOW,
    CODE_BLOCK_REGEX,
    CONFIG_FILE,
    FRONTMATTER_REGEX,
    IGNORED_DIRS,
    LAYERMAP_FILE,
    LINK_REGEX,
    NAMING_PATTERNS,
    PROFILES_FILE,
    ROOT_DIR,
    TITLE_REGEX,
)

# ── public API + SynapseEngine class + CLI ────────────────────────────────────
from synapse_engine import (  # noqa: F401
    SynapseEngine,
    # backward-compat aliases
    build_graph,
    build_graph_data,
    get_health_data,
    health_report,
    # CLI entry point
    main,
    query_graph,
    query_knowledge_graph,
    retrieve_context,
    search_knowledge,
)

# ── graph building ────────────────────────────────────────────────────────────
from synapse_graph import (  # noqa: F401
    _layer_map_tuple_cache,
    _resolve_layer_cached,
    calculate_edge_weight,
    check_naming_conventions,
    classify_edge_type,
    classify_node_type,
    compute_source_hash,
    extract_title,
    get_md_files,
    parse_frontmatter,
    parse_layermap,
    resolve_layer,
    scan_all_files,
    should_ignore_file,
)

# ── retrieval engine ──────────────────────────────────────────────────────────
from synapse_retrieval import (  # noqa: F401
    SEMANTIC_ENGINE,
    bm25_score,
    hybrid_retrieve,
    keyword_overlap_score,
    load_retrieval_profiles,
    load_search_config,
    retrieve_for_task,
    sync_vectors,
)

# ── re-declare __all__ so `from synapse import *` still works ─────────────────
__all__ = [
    # High-level API (recommended for FastAPI)
    "build_graph_data",
    "query_knowledge_graph",
    "retrieve_context",
    "search_knowledge",
    "get_health_data",
    # Backward-compat aliases (RFC-015 3-C)
    "build_graph",
    "query_graph",
    "health_report",
    # Low-level utilities (for advanced usage)
    "parse_layermap",
    "resolve_layer",
    "get_md_files",
    "scan_all_files",
    "hybrid_retrieve",
    "retrieve_for_task",
    "load_retrieval_profiles",
    "load_search_config",
    "find_islands",
    "find_hotspots",
    "find_layer_violations",
    # Output generators
    "generate_graph_json",
    "generate_health_md",
    "generate_graph_md",
    "generate_mermaid",
    "generate_meta_json",
    # Constants
    "ROOT_DIR",
    "BRAIN_DIR",
    # SynapseEngine
    "SynapseEngine",
]


if __name__ == "__main__":
    import sys
    sys.exit(main())
