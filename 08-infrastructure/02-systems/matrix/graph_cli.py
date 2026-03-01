#!/usr/bin/env python3
import argparse
import json

from graph_db import MatrixGraphDB
from spreading_activation import SpreadingActivation


def main():
    parser = argparse.ArgumentParser(description="SharedBrain Matrix Graph CLI (v2.0)")
    subparsers = parser.add_subparsers(dest="command")

    # Add Node
    p_add_node = subparsers.add_parser("add-node")
    p_add_node.add_argument("--type", required=True, choices=['episodic', 'semantic', 'theme', 'gene'])
    p_add_node.add_argument("--content", required=True)
    p_add_node.add_argument("--utility", type=float, default=0.5)
    p_add_node.add_argument("--metadata", type=str, help="JSON string")

    # Add Edge
    p_add_edge = subparsers.add_parser("add-edge")
    p_add_edge.add_argument("--source", required=True)
    p_add_edge.add_argument("--target", required=True)
    p_add_edge.add_argument("--predicate", required=True, choices=['CAUSAL_OF', 'PART_OF', 'ASSOCIATED_WITH', 'SEQUENTIAL'])
    p_add_edge.add_argument("--weight", type=float, default=1.0)

    # Recall (Spreading Activation)
    p_recall = subparsers.add_parser("recall")
    p_recall.add_argument("--seed", required=True, help="Seed node ID")
    p_recall.add_argument("--energy", type=float, default=1.0)
    p_recall.add_argument("--depth", type=int, default=3)
    p_recall.add_argument("--decay", type=float, default=0.7)
    p_recall.add_argument("--threshold", type=float, default=0.15)

    args = parser.parse_args()
    db = MatrixGraphDB()

    if args.command == "add-node":
        metadata = json.loads(args.metadata) if args.metadata else {}
        node_id = db.add_node(args.type, args.content, utility_q=args.utility, metadata=metadata)
        print(f"Added node: {node_id}")

    elif args.command == "add-edge":
        db.add_edge(args.source, args.target, args.predicate, weight=args.weight)
        print(f"Added edge: {args.source} --[{args.predicate}]--> {args.target}")

    elif args.command == "recall":
        engine = SpreadingActivation(db, decay_factor=args.decay, threshold=args.threshold, max_hops=args.depth)
        results = engine.activate([(args.seed, args.energy)])
        print(f"--- Recall Results for Seed: {args.seed} ---")
        for node in results:
            print(f"[{node['id']}] ({node['type']}) E={node['activated_energy']:.2f} Q={node['utility_q']:.2f}")
            print(f"Content: {node['content'][:100]}...")
            print("-" * 20)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
