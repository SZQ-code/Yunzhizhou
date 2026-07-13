"""Import one or more knowledge-graph JSON files into Neo4j."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from neo4j import GraphDatabase


_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def _safe_identifier(value: str, kind: str) -> str:
    """Validate a Cypher label or relationship type before interpolation."""
    normalized = value.strip().replace(" ", "_").replace("-", "_")
    if not _IDENTIFIER_PATTERN.fullmatch(normalized):
        raise ValueError(f"Invalid {kind}: {value!r}")
    return normalized


def _node_properties(node: dict[str, Any]) -> dict[str, Any]:
    raw_properties = node.get("properties", [])
    if isinstance(raw_properties, dict):
        properties = dict(raw_properties)
    elif isinstance(raw_properties, list):
        properties = {
            str(item["key"]): item.get("value", "")
            for item in raw_properties
            if isinstance(item, dict) and "key" in item
        }
    else:
        raise ValueError(f"Invalid properties for node {node.get('id')!r}")
    properties["id"] = str(node["id"])
    return properties


def load_graph(path: Path) -> dict[str, list[dict[str, Any]]]:
    """Load and validate a graph JSON document."""
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    nodes = data.get("nodes")
    edges = data.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        raise ValueError(f"{path} must contain nodes and edges lists")

    node_ids: set[str] = set()
    for node in nodes:
        if not isinstance(node, dict) or not node.get("id") or not node.get("label"):
            raise ValueError(f"{path} contains a node without id or label")
        node_id = str(node["id"])
        if node_id in node_ids:
            raise ValueError(f"{path} contains duplicate node id {node_id!r}")
        node_ids.add(node_id)
        _safe_identifier(str(node["label"]), "node label")
        _node_properties(node)

    missing_node_ids: set[str] = set()
    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError(f"{path} contains an invalid edge")
        source = str(edge.get("source", ""))
        target = str(edge.get("target", ""))
        relation = str(edge.get("type", ""))
        if source not in node_ids:
            missing_node_ids.add(source)
        if target not in node_ids:
            missing_node_ids.add(target)
        _safe_identifier(relation.upper(), "relationship type")

    for node_id in sorted(missing_node_ids):
        nodes.append(
            {
                "id": node_id,
                "label": "UnresolvedEntity",
                "properties": [{"key": "placeholder", "value": True}],
            }
        )
        node_ids.add(node_id)
    if missing_node_ids:
        print(f"Added {len(missing_node_ids)} placeholder nodes for {path}")

    return {"nodes": nodes, "edges": edges}


def import_graph(session: Any, graph: dict[str, list[dict[str, Any]]]) -> None:
    """Merge a validated graph into the current Neo4j database."""
    session.run(
        "CREATE CONSTRAINT entity_id_unique IF NOT EXISTS "
        "FOR (n:Entity) REQUIRE n.id IS UNIQUE"
    ).consume()

    for node in graph["nodes"]:
        label = _safe_identifier(str(node["label"]), "node label")
        session.run(
            f"MERGE (n:Entity {{id: $id}}) "
            f"SET n += $props SET n:`{label}`",
            id=str(node["id"]),
            props=_node_properties(node),
        ).consume()

    for edge in graph["edges"]:
        relation = _safe_identifier(str(edge["type"]).upper(), "relationship type")
        session.run(
            "MATCH (source:Entity {id: $source_id}) "
            "MATCH (target:Entity {id: $target_id}) "
            f"MERGE (source)-[r:`{relation}`]->(target)",
            source_id=str(edge["source"]),
            target_id=str(edge["target"]),
        ).consume()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_files", nargs="+", type=Path)
    parser.add_argument("--uri", default=None)
    parser.add_argument("--user", default=None)
    parser.add_argument("--password", default=None)
    parser.add_argument("--database", default=None)
    args = parser.parse_args()

    load_dotenv(_ENV_PATH)
    uri = args.uri or os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
    user = args.user or os.getenv("NEO4J_USER", "neo4j")
    password = args.password or os.getenv("NEO4J_PASSWORD")
    database = args.database or os.getenv("NEO4J_DATABASE", "neo4j")
    if not password:
        raise SystemExit("NEO4J_PASSWORD is required")

    loaded_graphs = [(path, load_graph(path.resolve())) for path in args.json_files]
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        with driver.session(database=database) as session:
            for path, graph in loaded_graphs:
                import_graph(session, graph)
                print(
                    f"Imported {path}: {len(graph['nodes'])} nodes, "
                    f"{len(graph['edges'])} relationships"
                )
            totals = session.run(
                "MATCH (n:Entity) "
                "WITH count(n) AS nodes "
                "MATCH ()-[r]->() "
                "RETURN nodes, count(r) AS relationships"
            ).single()
            print(
                f"Neo4j totals: {totals['nodes']} nodes, "
                f"{totals['relationships']} relationships"
            )
    finally:
        driver.close()


if __name__ == "__main__":
    main()
