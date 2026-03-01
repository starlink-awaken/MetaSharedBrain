#!/usr/bin/env python3
import argparse
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "matrix_data.json")


def load_db():
    if not os.path.exists(DB_PATH):
        return {"nodes": [], "relations": []}
    with open(DB_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_db(db):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)


def add_node(args):
    db = load_db()
    if any(n["id"] == args.id for n in db["nodes"]):
        print(f"Error: Node ID '{args.id}' already exists.")
        return

    node = {
        "id": args.id,
        "pillar": args.pillar,
        "layer": args.layer,
        "name": args.name,
        "type": args.type,
        "status": args.status,
    }
    db["nodes"].append(node)
    save_db(db)
    print(f"Successfully added node: {args.id}")


def add_relation(args):
    db = load_db()
    node_ids = [n["id"] for n in db["nodes"]]
    if args.source not in node_ids:
        print(f"Error: Source node '{args.source}' not found.")
        return
    if args.target not in node_ids:
        print(f"Error: Target node '{args.target}' not found.")
        return

    relation = {
        "source": args.source,
        "target": args.target,
        "relation_type": args.relation_type,
        "strength": args.strength,
    }
    db["relations"].append(relation)
    save_db(db)
    print(f"Successfully added relation: {args.source} -> {args.target}")


def list_all(args):
    db = load_db()
    print("--- Nodes ---")
    for n in db["nodes"]:
        print(
            f"[{n['id']}] P{n['pillar']} L{n['layer']} - {n['name']} ({n['type']}, {n['status']})"
        )

    print("\n--- Relations ---")
    for r in db["relations"]:
        print(
            f"{r['source']} --[{r['relation_type']}]--> {r['target']} (strength: {r['strength']})"
        )


def main():
    parser = argparse.ArgumentParser(description="Ten-Pillar Dynamic Matrix CLI")
    subparsers = parser.add_subparsers(dest="command")

    p_add_node = subparsers.add_parser("add-node")
    p_add_node.add_argument("--id", required=True)
    p_add_node.add_argument("--pillar", type=int, required=True)
    p_add_node.add_argument("--layer", type=int, required=True)
    p_add_node.add_argument("--name", required=True)
    p_add_node.add_argument(
        "--type",
        required=True,
        choices=[
            "VISION",
            "PHILOSOPHY",
            "RULE",
            "STRATEGY",
            "GOVERNANCE",
            "AGENT",
            "CONTEXT",
            "KNOWLEDGE",
            "INFRA",
            "OUTPUT",
        ],
    )
    p_add_node.add_argument(
        "--status", default="ACTIVE", choices=["DRAFT", "ACTIVE", "DEPRECATED", "ARCHIVED"]
    )

    p_add_rel = subparsers.add_parser("add-relation")
    p_add_rel.add_argument("--source", required=True)
    p_add_rel.add_argument("--target", required=True)
    p_add_rel.add_argument(
        "--relation_type",
        required=True,
        choices=[
            "DEFINES",
            "IMPLEMENTS",
            "DEPENDS_ON",
            "EVOLVES_FROM",
            "CONSTRANS",
            "REFERENCES",
            "COMPOSES",
        ],
    )
    p_add_rel.add_argument("--strength", type=float, default=1.0)

    p_gen = subparsers.add_parser("generate-graph")
    p_gen.add_argument("--output", default="09-output/04-visuals/matrix_graph.mmd")

    p_impact = subparsers.add_parser("analyze-impact")
    p_impact.add_argument("--id", required=True, help="Node ID to analyze impact for")
    p_impact.add_argument("--depth", type=int, default=2, help="Depth of impact analysis")

    subparsers.add_parser("list-all")

    args = parser.parse_args()
    if args.command == "add-node":
        add_node(args)
    elif args.command == "add-relation":
        add_relation(args)
    elif args.command == "generate-graph":
        generate_graph(args)
    elif args.command == "analyze-impact":
        analyze_impact(args)
    elif args.command == "list-all":
        list_all(args)
    else:
        parser.print_help()


def analyze_impact(args):
    db = load_db()
    node_id = args.id
    depth = args.depth

    nodes_by_id = {n["id"]: n for n in db["nodes"]}
    if node_id not in nodes_by_id:
        print(f"Error: Node ID '{node_id}' not found.")
        return

    print(f"=== Impact Analysis for: {node_id} ({nodes_by_id[node_id]['name']}) ===")

    print("\n[Downstream Impact] (Nodes that might be broken if this changes):")
    affected = set()
    to_visit = [(node_id, 0)]
    while to_visit:
        curr_id, curr_depth = to_visit.pop(0)
        if curr_depth >= depth:
            continue

        for r in db["relations"]:
            if r["source"] == curr_id:
                target_id = r["target"]
                if target_id not in affected:
                    affected.add(target_id)
                    node = nodes_by_id.get(target_id, {"name": "Unknown", "type": "Unknown"})
                    indent = "  " * (curr_depth + 1)
                    print(f"{indent}↳ {target_id} ({node['name']}) [{r['relation_type']}]")
                    to_visit.append((target_id, curr_depth + 1))

    print("\n[Upstream Dependencies] (Nodes that this node relies on):")
    dependencies = set()
    to_visit = [(node_id, 0)]
    while to_visit:
        curr_id, curr_depth = to_visit.pop(0)
        if curr_depth >= depth:
            continue

        for r in db["relations"]:
            if r["target"] == curr_id:
                source_id = r["source"]
                if source_id not in dependencies:
                    dependencies.add(source_id)
                    node = nodes_by_id.get(source_id, {"name": "Unknown", "type": "Unknown"})
                    indent = "  " * (curr_depth + 1)
                    print(f"{indent}↖ {source_id} ({node['name']}) [{r['relation_type']}]")
                    to_visit.append((source_id, curr_depth + 1))


def generate_graph(args):
    db = load_db()
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write("graph TD\n")
        f.write("    classDef pillar fill:#f9f,stroke:#333,stroke-width:2px;\n")

        for n in db["nodes"]:
            name = n.get("name", n["id"])
            ntype = n.get("type", "UNKNOWN")
            label = f"{name} ({ntype})"
            f.write(f'    {n["id"]}["{label}"]\n')
            if n.get("layer") == 0:
                f.write(f"    class {n['id']} pillar;\n")

        for r in db["relations"]:
            rel_type = r.get("relation_type", "DEPENDS_ON")
            f.write(f"    {r['source']} -->|{rel_type}| {r['target']}\n")

    print(f"Successfully generated graph to: {args.output}")


if __name__ == "__main__":
    main()
