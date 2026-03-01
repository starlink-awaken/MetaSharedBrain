#!/usr/bin/env python3
"""
synapse_engine.py — Public API, CLI commands, and SynapseEngine orchestrator.

Part of the Synapse v2 modular split (RFC-014 Phase 3-C).
Responsibilities:
  - High-level public API functions (importable by FastAPI and other modules)
  - CLI sub-commands (build / validate / health / query / retrieve / search)
  - SynapseEngine class: thin orchestrator that wraps the public functions
  - Backward-compat aliases (build_graph, query_graph, health_report)
"""

import argparse
import json
import sys
from collections import defaultdict

from synapse_analysis import (
    find_islands,
    find_layer_violations,
    generate_graph_json,
    generate_graph_md,
    generate_health_md,
    generate_mermaid,
    generate_meta_json,
)
from synapse_config import (
    BRAIN_DIR,
    C_BLUE,
    C_BOLD,
    C_CYAN,
    C_DIM,
    C_GREEN,
    C_RED,
    C_RESET,
    C_YELLOW,
    ROOT_DIR,
)
from synapse_graph import (
    compute_source_hash,
    get_md_files,
    parse_layermap,
    scan_all_files,
)
from synapse_retrieval import (
    hybrid_retrieve,
    load_retrieval_profiles,
    load_search_config,
    retrieve_for_task,
    sync_vectors,
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Public API exports (importable by FastAPI and other modules)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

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
    # SynapseEngine orchestrator class
    "SynapseEngine",
]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# High-level public API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def build_graph_data(parallel: bool = False) -> dict:
    """Build the complete knowledge graph from .md files.

    This is the primary entry point for programmatic usage.
    Scans all .md files, builds nodes/edges, detects broken links and islands.

    Args:
        parallel: Enable parallel file processing (only beneficial for >2000 files).

    Returns:
        dict with keys:
            - data: Full graph data (nodes, edges, anchors, broken_links, etc.)
            - source_hash: Content hash for staleness detection
            - files: List of scanned file paths
            - layer_map: Layer mapping dictionary
    """
    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map, parallel=parallel)
    source_hash = compute_source_hash(files)
    return {
        "data": data,
        "source_hash": source_hash,
        "files": files,
        "layer_map": layer_map,
    }


def query_knowledge_graph(file_path: str, graph: dict = None) -> dict:
    """Query relationships for a specific file.

    Args:
        file_path: Relative path or partial match string (e.g., 'SOUL.md').
        graph: Pre-built graph data from build_graph_data(). Built on-demand if None.

    Returns:
        dict with keys:
            - file: Resolved file path
            - node: Node metadata (layer, type, title, in/out degree, etc.)
            - incoming: List of edges pointing to this file
            - outgoing: List of edges from this file
        Or error dict: {"error": "not_found"|"multiple_matches", ...}
    """
    if graph is None:
        graph = build_graph_data()

    nodes = graph["data"]["nodes"]
    edges = graph["data"]["edges"]
    target = file_path

    if target not in nodes:
        matches = [p for p in nodes if target in p]
        if len(matches) == 1:
            target = matches[0]
        elif len(matches) > 1:
            return {"error": "multiple_matches", "matches": matches}
        else:
            return {"error": "not_found", "file": target}

    node = nodes[target]
    incoming = [e for e in edges if e["target"] == target]
    outgoing = [e for e in edges if e["source"] == target]

    return {
        "file": target,
        "node": node,
        "incoming": incoming,
        "outgoing": outgoing,
    }


def retrieve_context(task_desc: str) -> dict:
    """Retrieve recommended files for a task based on retrieval profiles.

    Args:
        task_desc: Natural language task description (e.g., '创建标准').

    Returns:
        dict with keys:
            - profile: Matched profile name
            - score: Match confidence score
            - must_read, should_read, context: File path lists
            - must_read_status, should_read_status, context_status:
              Lists of {path, exists} for each file
        Or error dict if no profiles found.
    """
    from synapse_config import PROFILES_FILE  # local import avoids module-level dependency

    profiles = load_retrieval_profiles()
    if not profiles:
        return {
            "error": "no_profiles",
            "message": f"No retrieval profiles found at {PROFILES_FILE}",
        }

    result = retrieve_for_task(task_desc, profiles)

    # Add file existence checks for each category
    for key in ("must_read", "should_read", "context"):
        files = result.get(key, [])
        result[f"{key}_status"] = [
            {"path": f, "exists": (ROOT_DIR / f).exists()} for f in files
        ]

    return result


def search_knowledge(query: str, config: dict = None, graph: dict = None) -> dict:
    """Protocol-M hybrid search across the knowledge graph.

    Combines BM25 + keyword overlap scoring with layer-aware boosting.

    Args:
        query: Search query string.
        config: Search config dict (from load_search_config). Uses defaults if None.
        graph: Pre-built graph data. Built on-demand if None.

    Returns:
        dict with keys:
            - query: The original query
            - config: Search configuration used
            - results: List of {path, score, layer, title, type, in_degree}
    """
    search_config = config or load_search_config()
    if graph is None:
        graph = build_graph_data()

    results = hybrid_retrieve(
        query, graph["data"]["nodes"], graph["data"]["edges"], search_config
    )

    return {
        "query": query,
        "config": search_config,
        "results": [
            {
                "path": path,
                "score": round(score, 4),
                "layer": node.get("layer", "L4"),
                "title": node.get("title", ""),
                "type": node.get("type", "document"),
                "in_degree": node.get("in_degree", 0),
            }
            for path, score, node in results
        ],
    }


def get_health_data(graph: dict = None) -> dict:
    """Get health metrics as structured data.

    Args:
        graph: Pre-built graph data. Built on-demand if None.

    Returns:
        dict with keys:
            - total_files, total_links, total_anchors: Counts
            - broken_links: List of broken link details
            - broken_count: Number of broken links
            - islands, island_count: Orphan files
            - layer_violations: Axiom-to-operational violations
            - naming_violations: Naming convention violations
            - hotspots: Most-referenced files
            - layer_distribution: Files per layer
            - coverage_pct: Percentage of connected files
            - connected_count: Number of connected files
            - warnings: List of warning messages
    """
    from synapse_analysis import find_hotspots  # local import to avoid circular risk

    if graph is None:
        graph = build_graph_data()

    data = graph["data"]
    nodes = data["nodes"]
    edges = data["edges"]

    layer_dist: dict = defaultdict(int)
    for node in nodes.values():
        layer_dist[node["layer"]] += 1

    islands = find_islands(nodes)
    connected = sum(
        1 for n in nodes.values() if n["in_degree"] > 0 or n["out_degree"] > 0
    )
    coverage = (connected / len(nodes) * 100) if nodes else 0

    return {
        "total_files": len(nodes),
        "total_links": len(edges),
        "total_anchors": len(data["anchors"]),
        "broken_links": data["broken_links"],
        "broken_count": len(data["broken_links"]),
        "islands": islands,
        "island_count": len(islands),
        "layer_violations": find_layer_violations(edges),
        "naming_violations": data.get("naming_violations", []),
        "hotspots": [
            {"path": path, "in_degree": in_deg, "title": title}
            for path, in_deg, title in find_hotspots(nodes, 15)
        ],
        "layer_distribution": dict(sorted(layer_dist.items())),
        "coverage_pct": round(coverage, 1),
        "connected_count": connected,
        "warnings": data["warnings"],
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SynapseEngine — thin orchestrator class
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


class SynapseEngine:
    """Thin orchestrator that wraps the synapse public-API functions.

    Provided for callers that prefer an object-oriented interface.

    Example::

        engine = SynapseEngine()
        graph = engine.build()
        results = engine.search("RFC governance", graph=graph)
    """

    def __init__(self, parallel: bool = False) -> None:
        self.parallel = parallel
        self._graph: dict | None = None

    # ------------------------------------------------------------------
    # Core operations
    # ------------------------------------------------------------------

    def build(self, parallel: bool = None) -> dict:
        """Build (or rebuild) the knowledge graph and cache it."""
        self._graph = build_graph_data(parallel=parallel if parallel is not None else self.parallel)
        return self._graph

    def _ensure_graph(self) -> dict:
        if self._graph is None:
            self.build()
        return self._graph  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Delegating wrappers
    # ------------------------------------------------------------------

    def query(self, file_path: str) -> dict:
        """Query relationships for a specific file."""
        return query_knowledge_graph(file_path, graph=self._ensure_graph())

    def search(self, query: str, config: dict = None) -> dict:
        """Hybrid search across the knowledge graph."""
        return search_knowledge(query, config=config, graph=self._ensure_graph())

    def retrieve(self, task_desc: str) -> dict:
        """Retrieve recommended files for a task."""
        return retrieve_context(task_desc)

    def health(self) -> dict:
        """Return structured health data."""
        return get_health_data(graph=self._ensure_graph())


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI commands
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def cmd_build(args) -> int:
    """Full compilation: scan → analyze → output all artifacts."""
    print(f"{C_BLUE}{C_BOLD}🧠 Synapse v2 — Building Knowledge Graph{C_RESET}")
    print(f"{C_DIM}   Root: {ROOT_DIR}{C_RESET}")
    print()

    # 1. Scan
    print(f"{C_CYAN}[1/4] Scanning .md files...{C_RESET}")
    layer_map = parse_layermap()
    files = get_md_files()
    print(f"       Found {len(files)} files, {len(layer_map)} layer rules")

    # 2. Build graph
    print(f"{C_CYAN}[2/4] Building graph...{C_RESET}")
    data = scan_all_files(files, layer_map)
    source_hash = compute_source_hash(files)

    nodes = data["nodes"]
    edges = data["edges"]
    broken = data["broken_links"]
    islands = find_islands(nodes)
    violations = find_layer_violations(edges)

    print(f"       {len(nodes)} nodes, {len(edges)} edges, {len(data['anchors'])} anchors")

    # 3. Generate outputs
    print(f"{C_CYAN}[3/4] Generating artifacts...{C_RESET}")
    BRAIN_DIR.mkdir(exist_ok=True)

    # graph.json
    graph_json = generate_graph_json(data, source_hash)
    (BRAIN_DIR / "graph.json").write_text(
        json.dumps(graph_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # graph.md
    graph_md = generate_graph_md(data)
    (BRAIN_DIR / "graph.md").write_text(graph_md, encoding="utf-8")

    # map.mermaid
    mermaid = generate_mermaid(data)
    (BRAIN_DIR / "map.mermaid").write_text(mermaid, encoding="utf-8")

    # health.md
    health = generate_health_md(data)
    (BRAIN_DIR / "health.md").write_text(health, encoding="utf-8")

    # RFC-027: Vector Sync
    sync_vectors(nodes)

    # meta.json
    meta = generate_meta_json(data, source_hash)
    (BRAIN_DIR / "meta.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"       Output: .brain/ ({5} files)")

    # 4. Summary
    print(f"{C_CYAN}[4/4] Summary:{C_RESET}")
    print()

    if broken:
        print(f"  {C_RED}❌ Broken links: {len(broken)}{C_RESET}")
        for bl in broken[:5]:
            print(f"     {bl['source']} → {bl['raw']}")
        if len(broken) > 5:
            print(f"     ... and {len(broken) - 5} more")
    else:
        print(f"  {C_GREEN}✅ No broken links{C_RESET}")

    if islands:
        print(f"  {C_YELLOW}🏝️  Islands: {len(islands)}{C_RESET}")
    else:
        print(f"  {C_GREEN}✅ No islands{C_RESET}")

    if violations:
        print(f"  {C_YELLOW}⚠️  Layer violations: {len(violations)}{C_RESET}")
    else:
        print(f"  {C_GREEN}✅ No layer violations{C_RESET}")

    naming_violations = data.get("naming_violations", [])
    if naming_violations:
        print(f"  {C_RED}❌ Naming violations: {len(naming_violations)}{C_RESET}")
        for nv in naming_violations[:5]:
            print(f"     {nv[0]}: {nv[1]}")
    else:
        print(f"  {C_GREEN}✅ No naming violations{C_RESET}")

    connected = sum(1 for n in nodes.values() if n["in_degree"] > 0 or n["out_degree"] > 0)
    coverage = (connected / len(nodes) * 100) if nodes else 0
    print(f"  📊 Coverage: {coverage:.1f}% ({connected}/{len(nodes)} connected)")
    print()
    print(f"{C_GREEN}{C_BOLD}✅ Build complete → .brain/{C_RESET}")

    return 0 if (not broken and not naming_violations) else 1


def cmd_validate(args) -> int:
    """Validate only — no output files, exit code reflects status."""
    print(f"{C_BLUE}🔍 Synapse v2 — Validating...{C_RESET}")

    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map)

    broken = data["broken_links"]
    find_islands(data["nodes"])

    naming_violations = data.get("naming_violations", [])
    if naming_violations:
        print(f"{C_RED}❌ Found {len(naming_violations)} naming violation(s):{C_RESET}")
        for nv in naming_violations:
            print(f"   {nv[0]}: {nv[1]}")

    if broken or (naming_violations and args.strict):
        if args.strict:
            print(f"\n{C_RED}Validation FAILED (strict mode){C_RESET}")
            return 1

    if not broken and not naming_violations:
        print(f"{C_GREEN}✅ All links and names valid{C_RESET}")

    return 0


def cmd_health(args) -> int:
    """Print health summary to stdout."""
    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map)

    health = generate_health_md(data)
    print(health)
    return 0


def cmd_query(args) -> int:
    """Query relationships for a specific file."""
    target = args.file
    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map)

    nodes = data["nodes"]
    edges = data["edges"]

    if target not in nodes:
        # Try partial match
        matches = [p for p in nodes if target in p]
        if len(matches) == 1:
            target = matches[0]
        elif len(matches) > 1:
            print(f"Multiple matches for '{target}':")
            for m in matches:
                print(f"  - {m}")
            return 1
        else:
            print(f"File not found: {target}")
            return 1

    node = nodes[target]
    print(f"\n{C_BOLD}📄 {target}{C_RESET}")
    print(f"   Layer: {node['layer']} | Type: {node['type']}")
    print(f"   Title: {node['title']}")
    print(f"   Size: {node['size_bytes']} bytes")
    print(f"   In-degree: {node['in_degree']} | Out-degree: {node['out_degree']}")

    if node["anchors"]:
        print(f"\n   {C_CYAN}Anchors:{C_RESET}")
        for a in node["anchors"]:
            print(f"     🔗 {a}")

    # Find incoming edges
    incoming = [e for e in edges if e["target"] == target]
    if incoming:
        print(f"\n   {C_GREEN}← Referenced by ({len(incoming)}):{C_RESET}")
        for e in incoming:
            print(f"     {e['source']} ({e['layer_flow']}, {e['weight']})")

    # Find outgoing edges
    outgoing = [e for e in edges if e["source"] == target]
    if outgoing:
        print(f"\n   {C_BLUE}→ References ({len(outgoing)}):{C_RESET}")
        for e in outgoing:
            print(f"     {e['target']} ({e['layer_flow']}, {e['weight']})")

    print()
    return 0


def cmd_retrieve(args) -> int:
    """Retrieve recommended files for a task."""
    task = args.task
    profiles = load_retrieval_profiles()

    if not profiles:
        from synapse_config import PROFILES_FILE

        print(f"{C_YELLOW}No retrieval profiles found at {PROFILES_FILE}{C_RESET}")
        print("Run 'synapse.py build' first to generate the .brain/ directory.")
        return 1

    result = retrieve_for_task(task, profiles)

    print(f"\n{C_BOLD}📋 Task: {task}{C_RESET}")
    print(f"   Matched Profile: {C_CYAN}{result['profile']}{C_RESET} (score: {result['score']})")
    print(f"   Description: {result.get('description', '')}")

    if result.get("layer_focus"):
        print(f"   Layer Focus: {result['layer_focus']}")

    must = result.get("must_read", [])
    should = result.get("should_read", [])
    context = result.get("context", [])

    if must:
        print(f"\n   {C_RED}{C_BOLD}MUST READ:{C_RESET}")
        for f in must:
            exists = "✅" if (ROOT_DIR / f).exists() else "❌"
            print(f"     {exists} {f}")

    if should:
        print(f"\n   {C_YELLOW}SHOULD READ:{C_RESET}")
        for f in should:
            exists = "✅" if (ROOT_DIR / f).exists() else "❌"
            print(f"     {exists} {f}")

    if context:
        print(f"\n   {C_DIM}CONTEXT (if needed):{C_RESET}")
        for f in context:
            exists = "✅" if (ROOT_DIR / f).exists() else "❌"
            print(f"     {exists} {f}")

    print()
    return 0


def cmd_search(args) -> int:
    """Protocol-M hybrid search across the knowledge graph."""
    query = args.query
    search_config = load_search_config()

    print(f"{C_BLUE}{C_BOLD}🔍 Protocol-M Hybrid Search{C_RESET}")
    print(f"   Query: {query}")
    print(
        f"   Weights: vector={search_config['hybrid_ratio']['vector']}, "
        f"bm25={search_config['hybrid_ratio']['bm25']}"
    )
    print(f"   Rerank: {search_config['rerank']} | Top-K: {search_config['top_k']}")
    print()

    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map)

    results = hybrid_retrieve(query, data["nodes"], data["edges"], search_config)

    if not results:
        print(f"  {C_YELLOW}No results found.{C_RESET}")
        return 0

    print(f"  {C_GREEN}Found {len(results)} results:{C_RESET}\n")
    print(f"  {'Rank':<5} {'Score':<8} {'Layer':<5} {'File':<50} {'Title'}")
    print(f"  {'─' * 5} {'─' * 8} {'─' * 5} {'─' * 50} {'─' * 30}")

    for i, (path, score, node) in enumerate(results, 1):
        layer = node.get("layer", "L4")
        title = node.get("title", "")[:30]
        print(f"  {i:<5} {score:<8.4f} {layer:<5} {path:<50} {title}")

    print()
    return 0


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synapse v2 — SharedBrain Knowledge Graph & Retrieval System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python synapse.py build                          # Full build
  python synapse.py validate --strict              # Strict validation (for pre-commit)
  python synapse.py health                         # Print health report
  python synapse.py query --file SOUL.md           # Query file relationships
  python synapse.py retrieve --task "创建标准"      # Task retrieval
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # build
    subparsers.add_parser("build", help="Full compilation")

    # validate
    validate_parser = subparsers.add_parser("validate", help="Validate links")
    validate_parser.add_argument(
        "--strict", action="store_true", help="Exit with error on broken links"
    )

    # health
    subparsers.add_parser("health", help="Health report")

    # query
    query_parser = subparsers.add_parser("query", help="Query file relationships")
    query_parser.add_argument("--file", required=True, help="File to query")

    # retrieve
    retrieve_parser = subparsers.add_parser("retrieve", help="Task retrieval")
    retrieve_parser.add_argument("--task", required=True, help="Task description")

    # search (Protocol-M)
    search_parser = subparsers.add_parser("search", help="Protocol-M hybrid search")
    search_parser.add_argument("--query", "-q", required=True, help="Search query")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    commands = {
        "build": cmd_build,
        "validate": cmd_validate,
        "health": cmd_health,
        "query": cmd_query,
        "retrieve": cmd_retrieve,
        "search": cmd_search,
    }

    return commands[args.command](args)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# RFC-015 3-C: Backward-compat aliases used by 10-support/01-scripts/cli.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

build_graph = build_graph_data          # alias: build_graph → build_graph_data
query_graph = query_knowledge_graph     # alias: query_graph → query_knowledge_graph
health_report = get_health_data         # alias: health_report → get_health_data


if __name__ == "__main__":
    sys.exit(main())
