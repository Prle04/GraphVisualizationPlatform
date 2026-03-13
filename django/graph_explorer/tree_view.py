from __future__ import annotations

from typing import Any

from graphVisualization.api.model import Graph, Node


def node_title(node: Node) -> str:
    return str(
        node.data.get("name")
        or node.data.get("title")
        or node.data.get("label")
        or node.id
    )


def choose_tree_root(graph: Graph) -> str | None:
    if graph is None or not graph.nodes:
        return None

    candidates = [
        node_id
        for node_id in graph.nodes
        if len(graph.incoming.get(node_id, {})) == 0
    ]

    if candidates:
        return sorted(candidates)[0]

    return next(iter(graph.nodes))


def build_tree_payload(graph: Graph, root_id: str | None = None) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if graph is None or not graph.nodes:
        return None, {}

    root_id = root_id or choose_tree_root(graph)
    if root_id is None:
        return None, {}

    nodes_dict: dict[str, Any] = {}

    for node_id, node in graph.nodes.items():
        nodes_dict[node_id] = {
            "id": node_id,
            "name": node_title(node),
            "data": node.data or {},
            "children_ids": sorted(graph.outgoing.get(node_id, {}).keys()),
            "expanded": False,
            "children": [],
        }

    root = {
        **nodes_dict[root_id],
        "expanded": True,
        "children": [],
    }

    return root, nodes_dict