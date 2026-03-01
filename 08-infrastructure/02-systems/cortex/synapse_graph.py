#!/usr/bin/env python3
"""
synapse_graph.py — Layer mapping, file scanning, and graph construction.

Part of the Synapse v2 modular split (RFC-014 Phase 3-C).
Responsibilities:
  - .layermap.yaml parsing and layer resolution (with LRU cache)
  - .md file discovery and individual file processing
  - Graph node/edge construction, edge classification, weight calculation
  - Naming convention validation
  - Source-hash computation for staleness detection
"""

import hashlib
import os
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import yaml
from synapse_config import (
    ANCHOR_REGEX,
    BACKTICK_PATH_REGEX,
    BRAIN_DIR,  # noqa: F401 — re-exported for callers that do `from synapse_graph import …`
    C_RED,
    C_RESET,
    CODE_BLOCK_REGEX,
    FRONTMATTER_REGEX,
    IGNORED_DIRS,
    LAYERMAP_FILE,
    LINK_REGEX,
    NAMING_PATTERNS,
    ROOT_DIR,
    TITLE_REGEX,
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Layer Mapping Parser
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def parse_layermap():
    """Parse .layermap.yaml to build file-path → layer mapping.

    Returns:
        dict: Full layermap data including mapping and contracts.
    """
    if not LAYERMAP_FILE.exists():
        return {}

    try:
        with open(LAYERMAP_FILE, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data or {}
    except Exception as e:
        print(f"{C_RED}Error reading .layermap.yaml: {e}{C_RESET}")
        return {}


# Global cache for layer map tuple conversion
_layer_map_tuple_cache = {}


def resolve_layer(rel_path: str, layermap_data: dict) -> str:
    """Resolve a relative file path to its layer using the layer map.

    This function is wrapped with caching via _resolve_layer_cached for performance.
    """
    # RFC-029: Deep tuple conversion for hashability
    mapping = layermap_data.get("layer_mapping", {})
    mapping_tuple = tuple(
        sorted(
            (layer, tuple(patterns)) if isinstance(patterns, list) else (layer, patterns)
            for layer, patterns in mapping.items()
        )
    )

    contracts = tuple(layermap_data.get("contract_extensions", []))
    whitelist = tuple(layermap_data.get("white_list_layers", []))

    return _resolve_layer_cached(rel_path, mapping_tuple, contracts, whitelist)


@lru_cache(maxsize=2048)  # Increased from 512 to handle large file counts
def _resolve_layer_cached(
    rel_path: str,
    layer_mapping_tuple: tuple,
    contracts: tuple,
    whitelist: tuple,
) -> str:
    """Cached implementation of layer resolution with RFC-029 Physical Ring."""
    layer_mapping = dict(layer_mapping_tuple)

    # 1. Base Resolution
    resolved_layer = "L4"
    if rel_path in layer_mapping:
        resolved_layer = layer_mapping[rel_path]
    else:
        for pattern, layer in layer_mapping.items():
            if pattern.endswith("/**"):
                prefix = pattern[:-3]
                if rel_path.startswith(prefix + "/") or rel_path == prefix:
                    resolved_layer = layer
                    break
            elif pattern == rel_path:
                resolved_layer = layer
                break
            elif pattern.startswith("**/"):
                suffix = pattern[3:]
                if rel_path.endswith(suffix):
                    resolved_layer = layer
                    break

    # 2. RFC-029 Physical Ring: Suffix Contract
    if resolved_layer not in whitelist:
        for ext in contracts:
            if rel_path.endswith(ext):
                return "L4_IGNORED"  # Special status for filtered files

    return resolved_layer


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Scanner helpers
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


def parse_frontmatter(content: str) -> dict:
    """Parse YAML frontmatter from markdown content."""
    match = FRONTMATTER_REGEX.search(content)
    if match:
        try:
            return yaml.safe_load(match.group(1)) or {}
        except Exception:
            return {}
    return {}


def should_ignore_file(frontmatter: dict) -> bool:
    """RFC-029: Semantic Ring - Check if file should be ignored based on tags."""
    # Check Status
    status = str(frontmatter.get("Status", "")).upper()
    if status in ("DEPRECATED", "OBSOLETE", "TRASH"):
        return True

    # Check Type
    doc_type = str(frontmatter.get("Type", "")).upper()
    if doc_type in ("ARTIFACT", "INTERNAL", "TEMP"):
        return True

    # Check Memory/Visibility
    memory = str(frontmatter.get("Memory", "")).upper()
    if memory == "EPHEMERAL":
        return True

    visibility = str(frontmatter.get("Visibility", "")).upper()
    if visibility == "PRIVATE":
        return True

    return False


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


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Edge helpers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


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
# Single-file processor
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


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

    # RFC-029: Semantic Ring Filtering
    frontmatter = parse_frontmatter(content)
    if should_ignore_file(frontmatter):
        return result

    # Extract metadata
    layer = resolve_layer(rel_path, layer_map)
    if layer == "L4_IGNORED":
        return result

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

        # RFC-Synapse-v2: Skip placeholders and documentation examples
        placeholders = ["path/to/", "相对路径", "example.com", "placeholder", "your-file"]
        if any(p in path_part for p in placeholders):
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


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Full graph scanner
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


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


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Naming convention checker + source hash
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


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
                violations.append(
                    (path, "Invalid RFC pattern (should be rfc--slug--YYYYMMDD.md)")
                )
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


