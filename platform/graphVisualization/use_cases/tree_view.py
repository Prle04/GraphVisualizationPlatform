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


def choose_tree_roots(graph: Graph) -> list[str]:
    if graph is None or not graph.nodes:
        return []

    node_ids = set(graph.nodes.keys())

    roots = [
        node_id
        for node_id in graph.nodes
        if len([
            parent_id
            for parent_id in graph.incoming.get(node_id, {}).keys()
            if parent_id in node_ids
        ]) == 0
    ]

    if roots:
        return sorted(roots)

    return [sorted(node_ids)[0]]

    #return [
    #     max(
    #         graph.nodes.keys(),
    #         key=lambda n: len(graph.outgoing.get(n, {}))
    #     )
    # ]


def build_tree_payload(
    graph: Graph,
    root_id: str | None = None
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if graph is None or not graph.nodes:
        return None, {}

    visible_node_ids = set(graph.nodes.keys())
    nodes_dict: dict[str, Any] = {}

    for node_id, node in graph.nodes.items():
        children_ids = sorted(
            child_id
            for child_id in graph.outgoing.get(node_id, {}).keys()
            if child_id in visible_node_ids
        )

        nodes_dict[node_id] = {
            "id": node_id,
            "name": node_title(node),
            "data": node.data or {},
            "children_ids": children_ids,
            "expanded": False,
            "children": [],
        }

    if root_id and root_id in nodes_dict:
        root = {
            **nodes_dict[root_id],
            "expanded": True,
            "children": [],
        }
        return root, nodes_dict

    root_ids = choose_tree_roots(graph)
    if not root_ids:
        return None, {}

    if len(root_ids) == 1:
        root = {
            **nodes_dict[root_ids[0]],
            "expanded": True,
            "children": [],
        }
        return root, nodes_dict

    synthetic_root = {
        "id": "__tree_root__",
        "name": "Graph",
        "data": {},
        "children_ids": root_ids,
        "expanded": True,
        "children": [],
    }

    return synthetic_root, nodes_dict