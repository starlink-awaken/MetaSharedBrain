#!/usr/bin/env python3
"""
Synapse v2 — SharedBrain Knowledge Graph & Retrieval System

编译型知识图谱引擎。从 .md 源文件自动构建结构化图谱，
提供断链检测、孤岛识别、层级违规检查和任务检索能力。

Usage:
    python synapse.py build              # 完整编译
    python synapse.py validate [--strict] # 仅校验
    python synapse.py health             # 健康报告
    python synapse.py query --file X     # 查询文件关系
    python synapse.py retrieve --task "..." # 任务检索

Authority: RFC Synapse Protocol v2 (rfc--synapse--protocol-v2-20260215.md)
Version: 2.0.0
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import yaml

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent  # SharedBrain/
BRAIN_DIR = ROOT_DIR / ".brain"
LAYERMAP_FILE = ROOT_DIR / ".layermap.yaml"
PROFILES_FILE = BRAIN_DIR / "retrieval-profiles.yaml"
CONFIG_FILE = Path(__file__).resolve().parent / "config.yaml"

# Regex patterns
LINK_REGEX = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
ANCHOR_REGEX = re.compile(r'<a\s+id="([^"]+)"\s*>\s*</a>')
CODE_BLOCK_REGEX = re.compile(r"```[\s\S]*?```", re.MULTILINE)
FRONTMATTER_REGEX = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
TITLE_REGEX = re.compile(r"^#\s+(.+)$", re.MULTILINE)
# Matches backtick-wrapped file paths like `path/to/file.md` or `./path/to/file.md`
# Must contain at least one / and end with .md or .yaml or .py or .mermaid
BACKTICK_PATH_REGEX = re.compile(
    r"`(\./)?([a-zA-Z0-9_@.-]+(?:/[a-zA-Z0-9_@.-]+)+\.(?:md|yaml|py|mermaid))`"
)

# Naming patterns for enforcement (Double-Hyphen Semantics)
NAMING_PATTERNS = {
    "rfc": re.compile(r"^rfc--[a-z0-9-]+--[0-9]{8}\.md$"),
    "report": re.compile(r"^report--[a-z0-9-]+--[0-9]{8}\.md$"),
    "prop": re.compile(r"^prop--[a-z0-9-]+--[0-9]{8}\.md$"),
    "feedback": re.compile(r"^feedback--[a-z0-9-]+--[a-z0-9-]+--[0-9]{8}\.md$"),
    "general": re.compile(r"^[a-z0-9@]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$"),
}

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Directories to ignore
IGNORED_DIRS = {
    ".git",
    ".claude",
    ".obsidian",
    ".vscode",
    ".serena",
    ".spec-workflow",
    ".ruff_cache",
    ".brain",
    ".gemini",
    "node_modules",
    "__pycache__",
    ".beads",
    ".agent",
    ".github",
    ".venv",
    # Archive directories - not scanned for links or broken links
    "02-archive",
}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Layer Mapping Parser
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def parse_layermap():
    """Parse .layermap.yaml to build file-path → layer mapping.

    Returns:
        dict: Mapping from glob pattern to layer name (e.g., {"00-origin/**": "L-2"})
    """
    layer_map = {}  # glob_pattern -> layer_name
    if not LAYERMAP_FILE.exists():
        return {}

    try:
        with open(LAYERMAP_FILE, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not data or "layer_mapping" not in data:
            return {}

        # Extract layer_mapping section
        layer_mapping = data["layer_mapping"]

        # Build the layer_map dictionary
        for layer, patterns in layer_mapping.items():
            if patterns:  # patterns should be a list
                for pattern in patterns:
                    layer_map[pattern] = layer

        return layer_map

    except yaml.YAMLError as e:
        print(f"{C_RED}Error parsing .layermap.yaml: {e}{C_RESET}")
        return {}
    except Exception as e:
        print(f"{C_RED}Unexpected error reading .layermap.yaml: {e}{C_RESET}")
        return {}


# Global cache for layer map tuple conversion
_layer_map_tuple_cache = {}


def resolve_layer(rel_path: str, layer_map: dict) -> str:
    """Resolve a relative file path to its layer using the layer map.

    This function is wrapped with caching via _resolve_layer_cached for performance.
    """
    # Use object id as cache key (each layer_map dict has unique id)
    layer_map_id = id(layer_map)

    if layer_map_id not in _layer_map_tuple_cache:
        _layer_map_tuple_cache[layer_map_id] = tuple(sorted(layer_map.items()))

    layer_map_tuple = _layer_map_tuple_cache[layer_map_id]
    return _resolve_layer_cached(rel_path, layer_map_tuple)


@lru_cache(maxsize=2048)  # Increased from 512 to handle large file counts
def _resolve_layer_cached(rel_path: str, layer_map_tuple: tuple) -> str:
    """Cached implementation of layer resolution."""
    layer_map = dict(layer_map_tuple)

    # 1. Exact match
    if rel_path in layer_map:
        return layer_map[rel_path]

    # 2. Glob match (directory/**)
    for pattern, layer in layer_map.items():
        if pattern.endswith("/**"):
            prefix = pattern[:-3]  # Remove /**
            if rel_path.startswith(prefix + "/") or rel_path == prefix:
                return layer
        elif pattern == rel_path:
            return layer

    # 3. Wildcard match (e.g., **/*.tmp)
    for pattern, layer in layer_map.items():
        if pattern.startswith("**/"):
            suffix = pattern[3:]  # Remove **/
            if rel_path.endswith(suffix):
                return layer

    # 4. Default
    return "L4"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Scanner
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def get_md_files() -> list:
    """Get all .md files, respecting ignored directories."""
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
        # Filter out ignored directories
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]

        for filename in filenames:
            if filename.endswith(".md"):
                files.append(Path(dirpath) / filename)
    return sorted(files)


def extract_title(content: str) -> str:
    """Extract the first H1 title from markdown content."""
    match = TITLE_REGEX.search(content)
    if match:
        title = match.group(1).strip()
        # Remove emoji and markdown formatting
        title = re.sub(r"[📋🔧🧠⚡️🏗️🌋💡📊🔍🎯📝🤝]", "", title).strip()
        return title[:80]  # Truncate
    return "(untitled)"


def classify_node_type(rel_path: str, layer: str) -> str:
    """Classify a file's semantic type."""
    name = Path(rel_path).name.lower()
    # Only root-level entry points (not nested README.md files)
    if name in ("soul.md", "agents.md", "metax.md", "claude.md", "contributing.md"):
        return "entry_point"
    if name == "readme.md" and "/" not in rel_path:
        return "entry_point"
    if "rfc" in name or "prop--" in name:
        return "rfc"
    if name.startswith("@worker") or name.startswith("worker-"):
        return "worker_profile"
    if layer in ("L-2", "L-1"):
        return "foundation"
    if layer == "L0":
        return "axiom"
    if "template" in rel_path.lower() or "template" in name:
        return "template"
    if "_index.md" in name or name == "index.md" or name == "readme.md":
        return "index"
    return "document"


def _process_single_file(filepath: Path, layer_map: dict) -> dict:
    """Process a single file and extract its graph data.

    Returns:
        dict with keys: node, edges, anchors_dict, broken_links, warnings
    """
    rel_path = str(filepath.relative_to(ROOT_DIR))
    result = {
        "node": None,
        "edges": [],
        "anchors_dict": {},
        "broken_links": [],
        "warnings": [],
    }

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception as e:
        result["warnings"].append(f"Cannot read {rel_path}: {e}")
        return result

    # Strip code blocks to avoid false positives
    content_clean = CODE_BLOCK_REGEX.sub("", content)

    # Extract metadata
    layer = resolve_layer(rel_path, layer_map)
    title = extract_title(content)
    node_type = classify_node_type(rel_path, layer)

    # Find anchors
    file_anchors = []
    for match in ANCHOR_REGEX.finditer(content_clean):
        anchor_id = match.group(1)
        result["anchors_dict"][anchor_id] = rel_path
        file_anchors.append(anchor_id)

    # Find links
    file_out_links = []
    for match in LINK_REGEX.finditer(content_clean):
        link_text = match.group(1)
        link_target = match.group(2)

        # Skip external links
        if link_target.startswith(("http://", "https://", "mailto:")):
            continue

        # Skip template/example links (ending with ... or containing ellipsis)
        if "..." in link_target or link_target.endswith("…"):
            continue

        # Skip file:/// local links (should be fixed, but don't count as broken)
        if link_target.startswith("file:///"):
            continue

        # Skip URL placeholder
        if link_target == "URL":
            continue

        # Parse target
        if "#" in link_target:
            path_part, anchor_part = link_target.split("#", 1)
        else:
            path_part, anchor_part = link_target, None

        # Skip pure anchors (same-file)
        if not path_part:
            continue

        # Resolve path
        if path_part.startswith("/"):
            resolved = ROOT_DIR / path_part.lstrip("/")
        else:
            resolved = (filepath.parent / path_part).resolve()

        try:
            target_rel = str(resolved.relative_to(ROOT_DIR))
        except ValueError:
            target_rel = str(resolved)

        # Normalize path separators
        target_rel = target_rel.replace("\\", "/")

        # Check existence
        target_exists = resolved.exists()
        if not target_exists:
            result["broken_links"].append(
                {
                    "source": rel_path,
                    "target": target_rel,
                    "raw": link_target,
                    "link_text": link_text,
                }
            )
            continue

        # Determine edge type
        target_layer = resolve_layer(target_rel, layer_map)
        edge_type = classify_edge_type(layer, target_layer, link_text)

        # Determine weight
        weight = calculate_edge_weight(layer, target_layer, edge_type)

        result["edges"].append(
            {
                "source": rel_path,
                "target": target_rel,
                "type": edge_type,
                "anchor": anchor_part,
                "weight": weight,
                "layer_flow": f"{layer}→{target_layer}",
                "link_text": link_text[:60],
            }
        )
        file_out_links.append(target_rel)

    # Find backtick path references (implicit links)
    seen_targets = set(file_out_links)
    for match in BACKTICK_PATH_REGEX.finditer(content_clean):
        bt_path = match.group(2)

        # Resolve relative to root
        resolved = ROOT_DIR / bt_path
        if not resolved.exists():
            resolved = (filepath.parent / bt_path).resolve()

        if not resolved.exists():
            continue

        try:
            target_rel_bt = str(resolved.relative_to(ROOT_DIR))
        except ValueError:
            continue

        target_rel_bt = target_rel_bt.replace("\\", "/")

        if target_rel_bt in seen_targets:
            continue
        seen_targets.add(target_rel_bt)

        target_layer = resolve_layer(target_rel_bt, layer_map)
        edge_type = "implicit"
        weight = calculate_edge_weight(layer, target_layer, edge_type)

        result["edges"].append(
            {
                "source": rel_path,
                "target": target_rel_bt,
                "type": edge_type,
                "anchor": None,
                "weight": weight,
                "layer_flow": f"{layer}→{target_layer}",
                "link_text": f"`{bt_path}`",
            }
        )
        file_out_links.append(target_rel_bt)

    # Build node
    result["node"] = {
        "rel_path": rel_path,
        "data": {
            "layer": layer,
            "type": node_type,
            "title": title,
            "size_bytes": filepath.stat().st_size,
            "anchors": file_anchors,
            "out_links": file_out_links,
        },
    }

    return result


def scan_all_files(
    files: list, layer_map: dict, parallel: bool = False, max_workers: int = 4
) -> dict:
    """Scan all files and build the complete graph data structure.

    Args:
        files: List of file paths to scan
        layer_map: Layer mapping dictionary
        parallel: Enable parallel processing (default: False - sequential faster for small workloads)
        max_workers: Number of parallel workers (default: 4)

    Returns:
        dict with keys: nodes, edges, anchors, broken_links, naming_violations, warnings

    Note:
        Parallel processing has overhead. Only beneficial for very large workloads (>2000 files
        or >100MB total size). For typical SharedBrain usage (~500-1000 files), sequential
        processing is faster due to lower overhead.
    """
    nodes = {}
    edges = []
    anchors = {}
    broken_links = []
    warnings = []

    # Calculate total workload for intelligent parallel decision
    if parallel:
        total_size_mb = sum(f.stat().st_size for f in files) / (1024 * 1024)

        # Auto-disable parallel if workload too small
        if len(files) < 2000 and total_size_mb < 100:
            warnings.append(
                f"⚠️  Parallel processing disabled: workload too small "
                f"({len(files)} files, {total_size_mb:.1f}MB). "
                f"Sequential mode faster due to overhead."
            )
            parallel = False

    if parallel:
        # Parallel processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_file = {
                executor.submit(_process_single_file, filepath, layer_map): filepath
                for filepath in files
            }

            # Collect results as they complete
            for future in as_completed(future_to_file):
                try:
                    result = future.result()

                    # Merge node
                    if result["node"]:
                        rel_path = result["node"]["rel_path"]
                        nodes[rel_path] = result["node"]["data"]

                    # Merge edges
                    edges.extend(result["edges"])

                    # Merge anchors (check for duplicates)
                    for anchor_id, anchor_path in result["anchors_dict"].items():
                        if anchor_id in anchors:
                            warnings.append(
                                f"Duplicate anchor '{anchor_id}' in {anchor_path} "
                                f"(first seen in {anchors[anchor_id]})"
                            )
                        anchors[anchor_id] = anchor_path

                    # Merge broken links and warnings
                    broken_links.extend(result["broken_links"])
                    warnings.extend(result["warnings"])

                except Exception as e:
                    filepath = future_to_file[future]
                    warnings.append(f"Error processing {filepath}: {e}")
    else:
        # Sequential processing (for small workloads or when parallel=False)
        for filepath in files:
            result = _process_single_file(filepath, layer_map)

            # Merge results
            if result["node"]:
                rel_path = result["node"]["rel_path"]
                nodes[rel_path] = result["node"]["data"]

            edges.extend(result["edges"])

            for anchor_id, anchor_path in result["anchors_dict"].items():
                if anchor_id in anchors:
                    warnings.append(
                        f"Duplicate anchor '{anchor_id}' in {anchor_path} "
                        f"(first seen in {anchors[anchor_id]})"
                    )
                anchors[anchor_id] = anchor_path

            broken_links.extend(result["broken_links"])
            warnings.extend(result["warnings"])

    # Calculate in-degree
    in_degree = defaultdict(int)
    out_degree = defaultdict(int)
    for edge in edges:
        in_degree[edge["target"]] += 1
        out_degree[edge["source"]] += 1

    for path, node in nodes.items():
        node["in_degree"] = in_degree.get(path, 0)
        node["out_degree"] = out_degree.get(path, 0)

    return {
        "nodes": nodes,
        "edges": edges,
        "anchors": anchors,
        "broken_links": broken_links,
        "naming_violations": check_naming_conventions(list(nodes.keys())),
        "warnings": warnings,
    }


def classify_edge_type(src_layer: str, tgt_layer: str, link_text: str) -> str:
    """Classify the semantic type of an edge."""
    text_lower = link_text.lower()

    # Authoritative references (pointing to axioms/rules)
    if tgt_layer in ("L-2", "L-1", "L0"):
        if any(kw in text_lower for kw in ["规则", "rule", "公理", "axiom", "法则", "law"]):
            return "authoritative"

    # Template/example references
    if any(kw in text_lower for kw in ["模板", "template", "示例", "example"]):
        return "example"

    # Cross-references within same layer
    if src_layer == tgt_layer:
        return "sibling"

    # Upward references (lower layer referencing higher)
    layer_order = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    try:
        src_idx = layer_order.index(src_layer)
        tgt_idx = layer_order.index(tgt_layer)
        if tgt_idx < src_idx:
            return "upward"  # Referencing a higher authority
        elif tgt_idx > src_idx:
            return "downward"  # Referencing implementation
    except ValueError:
        pass

    return "reference"


def calculate_edge_weight(src_layer: str, tgt_layer: str, edge_type: str) -> str:
    """Calculate edge weight based on layer and type."""
    if edge_type == "authoritative":
        return "high"
    if tgt_layer in ("L-2", "L-1"):
        return "high"
    if tgt_layer == "L0":
        return "medium"
    if edge_type == "sibling":
        return "medium"
    return "low"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Analyzers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def find_islands(nodes: dict) -> list:
    """Find orphan files (in_degree=0 AND out_degree=0), excluding entry points."""
    islands = []
    for path, node in nodes.items():
        if node["type"] == "entry_point":
            continue
        if node["in_degree"] == 0 and node["out_degree"] == 0:
            islands.append(path)
    return sorted(islands)


def find_hotspots(nodes: dict, top_n: int = 10) -> list:
    """Find most-referenced files."""
    ranked = sorted(nodes.items(), key=lambda x: x[1]["in_degree"], reverse=True)
    return [(path, node["in_degree"], node["title"]) for path, node in ranked[:top_n]]


def check_naming_conventions(paths: list) -> list:
    """Check if file names follow the Document Standard (L2)."""
    violations = []
    for path in paths:
        path_obj = Path(path)
        filename = path_obj.name

        # Skip root level README/SOUL etc.
        if filename in (
            "README.md",
            "SOUL.md",
            "AGENTS.md",
            "METAX.md",
            "CLAUDE.md",
            "CONTRIBUTING.md",
            "INDEX.md",
        ):
            continue

        # 1. Check general kebab-case
        # Allow @ for roles, allow multiple - and _ for separators (Double-Hyphen Semantics)
        if not re.match(r"^[a-z0-9@_]+([-_]+[a-z0-9]+)*(\.[a-z0-9]+)?$", filename):
            violations.append((path, "Must be lowercase kebab-case (a-z, 0-9, -, _)"))
            continue

        # 2. Check specific semantic types (Double-Hyphen Semantics)
        if filename.startswith("rfc--"):
            if not NAMING_PATTERNS["rfc"].match(filename):
                violations.append((path, "Invalid RFC pattern (should be rfc--slug--YYYYMMDD.md)"))
        elif filename.startswith("report--"):
            if not NAMING_PATTERNS["report"].match(filename):
                violations.append(
                    (
                        path,
                        "Invalid Report pattern (should be report--slug--YYYYMMDD.md)",
                    )
                )
        elif filename.startswith("prop--"):
            if not NAMING_PATTERNS["prop"].match(filename):
                violations.append(
                    (path, "Invalid Prop pattern (should be prop--slug--YYYYMMDD.md)")
                )
        elif filename.startswith("feedback--"):
            if not NAMING_PATTERNS["feedback"].match(filename):
                violations.append(
                    (
                        path,
                        "Invalid Feedback pattern (should be feedback--agent--task--YYYYMMDD.md)",
                    )
                )

    return violations


def find_layer_violations(edges: list) -> list:
    """Find edges that violate the derivation chain (lower layer depending on higher)."""
    layer_order = {"L-2": 0, "L-1": 1, "L0": 2, "L1": 3, "L2": 4, "L3": 5, "L4": 6}
    violations = []

    for edge in edges:
        flow = edge["layer_flow"]
        parts = flow.split("→")
        if len(parts) == 2:
            src_layer, tgt_layer = parts
            src_rank = layer_order.get(src_layer, 6)
            tgt_rank = layer_order.get(tgt_layer, 6)
            # Higher layer depends on lower layer → violation
            # (e.g., L0 file has an outgoing link to L3 file = derivation direction, OK)
            # (e.g., L0 file has an outgoing link that DEPENDS on L3 = unusual but not violation)
            # Actual violation: content in higher layer (L-2/L-1/L0) referencing
            # implementation in lower layer (L3/L4) in a dependency manner
            # For now, flag L-2/L-1/L0 → L3/L4 as warnings only
            if src_rank <= 2 and tgt_rank >= 5:  # L0 or above pointing to L3 or below
                violations.append(
                    {
                        "source": edge["source"],
                        "target": edge["target"],
                        "flow": flow,
                        "type": "axiom_to_operational",
                    }
                )

    return violations


def compute_source_hash(files: list) -> str:
    """Compute a hash of all source files for staleness detection."""
    hasher = hashlib.sha256()
    for f in files:
        try:
            stat = f.stat()
            hasher.update(f"{f}:{stat.st_mtime}:{stat.st_size}".encode())
        except OSError:
            pass
    return hasher.hexdigest()[:16]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Output Generators
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def generate_graph_json(data: dict, source_hash: str) -> dict:
    """Generate the graph.json output."""
    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).isoformat()

    nodes = data["nodes"]
    edges = data["edges"]

    # Layer distribution
    layer_dist = defaultdict(int)
    for node in nodes.values():
        layer_dist[node["layer"]] += 1

    graph = {
        "version": "2.0",
        "compiled_at": now,
        "source_hash": source_hash,
        "stats": {
            "total_files": len(nodes),
            "total_links": len(edges),
            "total_anchors": len(data["anchors"]),
            "broken_links": len(data["broken_links"]),
            "islands": len(find_islands(nodes)),
            "warnings": len(data["warnings"]),
            "layer_distribution": dict(sorted(layer_dist.items())),
        },
        "nodes": {},
        "edges": [],
    }

    # Add nodes (sorted by layer then path)
    for path in sorted(nodes.keys(), key=lambda p: (nodes[p]["layer"], p)):
        node = nodes[path]
        graph["nodes"][path] = {
            "layer": node["layer"],
            "type": node["type"],
            "title": node["title"],
            "size_bytes": node["size_bytes"],
            "in_degree": node["in_degree"],
            "out_degree": node["out_degree"],
            "anchors": node["anchors"],
        }

    # Add edges
    for edge in edges:
        graph["edges"].append(
            {
                "source": edge["source"],
                "target": edge["target"],
                "type": edge["type"],
                "weight": edge["weight"],
                "layer_flow": edge["layer_flow"],
                "anchor": edge.get("anchor"),
                "link_text": edge.get("link_text", ""),
            }
        )

    return graph


def generate_health_md(data: dict) -> str:
    """Generate the health.md report."""
    nodes = data["nodes"]
    edges = data["edges"]
    broken = data["broken_links"]
    warnings = data["warnings"]
    islands = find_islands(nodes)
    hotspots = find_hotspots(nodes, 15)
    violations = find_layer_violations(edges)

    # Layer distribution
    layer_dist = defaultdict(int)
    for node in nodes.values():
        layer_dist[node["layer"]] += 1

    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("# 🧠 SharedBrain 健康报告")
    lines.append(f"> 编译时间: {now} | 文件数: {len(nodes)}")
    lines.append("")

    # --- Stats ---
    lines.append("## 📊 统计概览")
    lines.append("")
    lines.append("| 指标 | 值 |")
    lines.append("| :--- | :--- |")
    lines.append(f"| 文件总数 | {len(nodes)} |")
    lines.append(f"| 内部链接 | {len(edges)} |")
    lines.append(f"| 语义锚点 | {len(data['anchors'])} |")

    broken_status = f"{len(broken)} ✅" if len(broken) == 0 else f"**{len(broken)}** ❌"
    lines.append(f"| 断链 | {broken_status} |")

    island_status = f"{len(islands)} ✅" if len(islands) == 0 else f"{len(islands)} ⚠️"
    lines.append(f"| 孤岛文件 | {island_status} |")

    violation_status = f"{len(violations)} ✅" if len(violations) == 0 else f"{len(violations)} ⚠️"
    lines.append(f"| 层级违规 | {violation_status} |")

    naming_violations = data.get("naming_violations", [])
    naming_status = (
        f"{len(naming_violations)} ✅"
        if len(naming_violations) == 0
        else f"**{len(naming_violations)}** ❌"
    )
    lines.append(f"| 命名违规 | {naming_status} |")

    lines.append(f"| 警告 | {len(warnings)} |")

    # Coverage: (files with at least 1 in or out link) / total
    connected = sum(1 for n in nodes.values() if n["in_degree"] > 0 or n["out_degree"] > 0)
    coverage = (connected / len(nodes) * 100) if nodes else 0
    lines.append(f"| 连通覆盖率 | {coverage:.1f}% |")
    lines.append("")

    # --- Layer Distribution ---
    lines.append("## 🏗️ 层级分布")
    lines.append("")
    lines.append("| 层级 | 文件数 | 占比 |")
    lines.append("| :--- | :--- | :--- |")
    layer_order = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    layer_labels = {
        "L-2": "L-2 起源",
        "L-1": "L-1 哲学",
        "L0": "L0 天道",
        "L1": "L1 愿景",
        "L2": "L2 治理",
        "L3": "L3 执行",
        "L4": "L4 运营",
    }
    for layer in layer_order:
        count = layer_dist.get(layer, 0)
        pct = (count / len(nodes) * 100) if nodes else 0
        label = layer_labels.get(layer, layer)
        bar = "█" * int(pct / 3)
        lines.append(f"| {label} | {count} | {bar} {pct:.1f}% |")
    lines.append("")

    # --- Broken Links ---
    if broken:
        lines.append("## ❌ 断链列表")
        lines.append("")
        lines.append("| 源文件 | 断链目标 | 链接文本 |")
        lines.append("| :--- | :--- | :--- |")
        for bl in broken[:30]:  # Cap at 30
            lines.append(f"| `{bl['source']}` | `{bl['raw']}` | {bl['link_text'][:40]} |")
        if len(broken) > 30:
            lines.append(f"| ... | *共 {len(broken)} 条* | |")
        lines.append("")

    # --- Islands ---
    if islands:
        lines.append("## 🏝️ 孤岛文件 (In=0, Out=0)")
        lines.append("")
        for island in islands[:20]:
            layer = nodes[island]["layer"]
            lines.append(f"- `{island}` ({layer})")
        if len(islands) > 20:
            lines.append(f"- ... 共 {len(islands)} 个")
        lines.append("")

    # --- Hotspots ---
    lines.append("## 🔥 热点文件 (被引用最多)")
    lines.append("")
    lines.append("| 排名 | 文件 | 层级 | 被引用 | 标题 |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for i, (path, in_deg, title) in enumerate(hotspots, 1):
        layer = nodes[path]["layer"]
        lines.append(f"| {i} | `{path}` | {layer} | {in_deg} | {title[:40]} |")
    lines.append("")

    # --- Layer Violations ---
    if violations:
        lines.append("## ⚠️ 层级违规 (公理层引用运营层)")
        lines.append("")
        lines.append("| 源文件 | 目标文件 | 层级流向 |")
        lines.append("| :--- | :--- | :--- |")
        for v in violations[:20]:
            lines.append(f"| `{v['source']}` | `{v['target']}` | {v['flow']} |")
        lines.append("")

    # --- Warnings ---
    if warnings:
        lines.append("## 💡 警告")
        lines.append("")
        for w in warnings[:20]:
            lines.append(f"- {w}")
        lines.append("")

    # --- Naming Violations ---
    if naming_violations:
        lines.append("## 📁 命名违规列表")
        lines.append("")
        lines.append("| 文件 | 错误原因 |")
        lines.append("| :--- | :--- |")
        for nv in naming_violations[:30]:  # Cap at 30
            lines.append(f"| `{nv[0]}` | {nv[1]} |")
        if len(naming_violations) > 30:
            lines.append(f"| ... | *共 {len(naming_violations)} 条* |")
        lines.append("")

    lines.append("---")
    lines.append("*此报告由 `synapse.py build` 自动生成，请勿手动编辑。*")
    lines.append("")

    return "\n".join(lines)


def generate_graph_md(data: dict) -> str:
    """Generate a human-readable graph summary."""
    nodes = data["nodes"]
    data["edges"]

    lines = []
    lines.append("# 🗺️ SharedBrain 知识图谱")
    lines.append("> 此文件由 `synapse.py build` 自动生成")
    lines.append("")

    # Group nodes by layer
    by_layer = defaultdict(list)
    for path, node in nodes.items():
        by_layer[node["layer"]].append((path, node))

    layer_order = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    layer_names = {
        "L-2": "起源层 (Origin)",
        "L-1": "哲学层 (Philosophy)",
        "L0": "天道层 (Heaven)",
        "L1": "愿景层 (Vision)",
        "L2": "治理层 (Governance)",
        "L3": "执行层 (Actors & Context)",
        "L4": "运营层 (Operations)",
    }

    for layer in layer_order:
        items = by_layer.get(layer, [])
        if not items:
            continue

        name = layer_names.get(layer, layer)
        lines.append(f"## {layer}: {name} ({len(items)} files)")
        lines.append("")
        lines.append("| 文件 | 类型 | In | Out | 标题 |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")

        for path, node in sorted(items, key=lambda x: x[0]):
            lines.append(
                f"| `{path}` | {node['type']} "
                f"| {node['in_degree']} | {node['out_degree']} "
                f"| {node['title'][:50]} |"
            )
        lines.append("")

    lines.append("---")
    lines.append("*此文件由 `synapse.py build` 自动生成，请勿手动编辑。*")
    lines.append("")

    return "\n".join(lines)


def generate_mermaid(data: dict) -> str:
    """Generate a Mermaid graph visualization."""
    nodes = data["nodes"]
    edges = data["edges"]

    lines = []
    lines.append("graph TD")

    # Style classes by layer
    lines.append("    classDef origin fill:#ff6b6b,stroke:#c92a2a,stroke-width:2px,color:#fff;")
    lines.append("    classDef philosophy fill:#cc5de8,stroke:#9c36b5,stroke-width:2px,color:#fff;")
    lines.append("    classDef heaven fill:#ff922b,stroke:#e8590c,stroke-width:2px,color:#fff;")
    lines.append("    classDef vision fill:#fcc419,stroke:#f08c00,stroke-width:1px;")
    lines.append("    classDef govern fill:#51cf66,stroke:#2b8a3e,stroke-width:1px;")
    lines.append("    classDef execute fill:#339af0,stroke:#1864ab,stroke-width:1px,color:#fff;")
    lines.append("    classDef operate fill:#868e96,stroke:#495057,stroke-width:1px;")
    lines.append("    classDef entry fill:#20c997,stroke:#099268,stroke-width:3px,color:#fff;")

    layer_class = {
        "L-2": "origin",
        "L-1": "philosophy",
        "L0": "heaven",
        "L1": "vision",
        "L2": "govern",
        "L3": "execute",
        "L4": "operate",
    }

    def sanitize_id(path: str) -> str:
        return re.sub(r"[^a-zA-Z0-9]", "_", path)

    # Filter: only show files with connections, limit for readability
    connected_nodes = set()
    for edge in edges:
        connected_nodes.add(edge["source"])
        connected_nodes.add(edge["target"])

    # Limit to top connected nodes for readability
    node_importance = {}
    for path in connected_nodes:
        if path in nodes:
            n = nodes[path]
            node_importance[path] = n["in_degree"] + n["out_degree"]

    # Take top 50 nodes
    top_nodes = sorted(node_importance.keys(), key=lambda p: node_importance[p], reverse=True)[:50]
    top_set = set(top_nodes)

    # Add nodes
    for path in top_nodes:
        node = nodes.get(path, {})
        node_id = sanitize_id(path)
        label = Path(path).name
        layer = node.get("layer", "L4")
        cls = layer_class.get(layer, "operate")

        if node.get("type") == "entry_point":
            cls = "entry"

        lines.append(f'    {node_id}["{label}"]:::{cls}')

    # Add edges (only between top nodes)
    for edge in edges:
        if edge["source"] in top_set and edge["target"] in top_set:
            src_id = sanitize_id(edge["source"])
            tgt_id = sanitize_id(edge["target"])
            if edge["weight"] == "high":
                lines.append(f"    {src_id} ==> {tgt_id}")
            else:
                lines.append(f"    {src_id} --> {tgt_id}")

    lines.append("")
    return "\n".join(lines)


def generate_meta_json(data: dict, source_hash: str) -> dict:
    """Generate meta.json for staleness detection."""
    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).isoformat()

    return {
        "version": "2.0",
        "compiled_at": now,
        "source_hash": source_hash,
        "file_count": len(data["nodes"]),
        "edge_count": len(data["edges"]),
        "broken_count": len(data["broken_links"]),
        "island_count": len(find_islands(data["nodes"])),
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Retrieval Engine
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
    config = {}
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


def bm25_score(
    query_terms: list, doc_terms: list, avg_dl: float, k1: float = 1.5, b: float = 0.75
) -> float:
    """BM25 scoring for a single document."""
    score = 0.0
    dl = len(doc_terms)
    term_freq = defaultdict(int)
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


def hybrid_retrieve(query: str, nodes: dict, edges: list, config: dict) -> list:
    """Protocol-M hybrid retrieval: combine BM25 + vector-like scoring."""
    query_terms = [t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", query) if len(t) > 1]
    if not query_terms:
        return []

    vector_weight = config["hybrid_ratio"]["vector"]
    bm25_weight = config["hybrid_ratio"]["bm25"]
    top_k = config.get("top_k", 10)

    all_docs = {}
    for path, node in nodes.items():
        title_terms = [
            t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", node.get("title", "")) if len(t) > 1
        ]
        path_terms = [t.lower() for t in re.split(r"[\s/\-_.,;:!?]+", path) if len(t) > 1]
        doc_terms = title_terms + path_terms
        all_docs[path] = {
            "terms": doc_terms,
            "node": node,
        }

    avg_dl = sum(len(d["terms"]) for d in all_docs.values()) / max(len(all_docs), 1)

    scored = []
    for path, doc in all_docs.items():
        bm25_s = bm25_score(query_terms, doc["terms"], avg_dl)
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
                and any(p == e["source"] or p == e["target"] for p, _, _ in top_candidates[:top_k])
            )
            top_candidates[i] = (path, score * (1 + connected_in_top * 0.05), node)
        top_candidates.sort(key=lambda x: x[1], reverse=True)
        scored = top_candidates

    return scored[:top_k]


def load_retrieval_profiles() -> dict:
    """Load retrieval profiles from YAML (simple parser)."""
    if not PROFILES_FILE.exists():
        return {}

    content = PROFILES_FILE.read_text(encoding="utf-8")
    profiles = {}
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


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI Commands
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def cmd_build(args):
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


def cmd_validate(args):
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


def cmd_health(args):
    """Print health summary to stdout."""
    layer_map = parse_layermap()
    files = get_md_files()
    data = scan_all_files(files, layer_map)

    health = generate_health_md(data)
    print(health)
    return 0


def cmd_query(args):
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


def cmd_retrieve(args):
    """Retrieve recommended files for a task."""
    task = args.task
    profiles = load_retrieval_profiles()

    if not profiles:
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


def cmd_search(args):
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


def main():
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


if __name__ == "__main__":
    sys.exit(main())
