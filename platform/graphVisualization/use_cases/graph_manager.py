from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from graphVisualization.api.model.graphClass import Graph, Node


@dataclass
class FilterRule:
    id: str
    query: str


@dataclass
class SearchRule:
    id: str
    query: str


class GraphManager:
    def __init__(self):
        self.original_graph: Graph | None = None
        self.current_graph: Graph | None = None

        self._searches: list[SearchRule] = []
        self._filters: list[FilterRule] = []

        self._operations: list[dict[str, Any]] = []
        self._operation_counter = 1
        self._search_counter = 1
        self._filter_counter = 1

    def set_original_graph(self, graph: Graph | None):
        self.original_graph = self._clone_graph(graph)
        self.current_graph = self._clone_graph(graph)
        self._searches = []
        self._filters = []
        self._operations = []
        self._operation_counter = 1
        self._search_counter = 1
        self._filter_counter = 1

    def clear_graph(self):
        directed = True
        if self.original_graph is not None:
            directed = self.original_graph.directed
        self.set_original_graph(Graph(directed=directed))

    def get_current_graph(self) -> Graph | None:
        return self.current_graph

    def get_filters(self) -> list[FilterRule]:
        return list(self._filters)

    def get_searches(self) -> list[SearchRule]:
        return list(self._searches)

    def get_changes_summary(self) -> dict[str, int]:
        summary = {
            "add_node": 0,
            "edit_node": 0,
            "delete_node": 0,
            "add_edge": 0,
            "edit_edge": 0,
            "delete_edge": 0,
        }
        for op in self._operations:
            summary[op["type"]] = summary.get(op["type"], 0) + 1
        return summary

    def add_search(self, query: str) -> SearchRule:
        normalized = (query or "").strip()
        if not normalized:
            raise ValueError("Search query cannot be empty.")
        rule = SearchRule(id=f"s_{self._search_counter}", query=normalized)
        self._search_counter += 1
        self._searches.append(rule)
        self._recompute_current_graph()
        return rule

    def remove_search(self, search_id: str) -> bool:
        previous = len(self._searches)
        self._searches = [s for s in self._searches if s.id != search_id]
        changed = len(self._searches) != previous
        if changed:
            self._recompute_current_graph()
        return changed

    def clear_search(self):
        self._searches = []
        self._recompute_current_graph()

    def add_filter(self, query: str) -> FilterRule:
        rule = FilterRule(id=f"f_{self._filter_counter}", query=query)
        self._filter_counter += 1
        self._filters.append(rule)
        try:
            self._recompute_current_graph()
        except Exception:
            self._filters.pop()
            self._filter_counter -= 1
            self._recompute_current_graph()
            raise
        return rule

    def remove_filter(self, filter_id: str) -> bool:
        previous = len(self._filters)
        self._filters = [f for f in self._filters if f.id != filter_id]
        changed = len(self._filters) != previous
        if changed:
            self._recompute_current_graph()
        return changed

    def clear_filters(self):
        self._filters = []
        self._recompute_current_graph()

    def add_node(self, node_id: str, properties: dict[str, Any] | None = None):
        properties = properties or {}
        self._append_and_recompute({"type": "add_node", "id": node_id, "properties": deepcopy(properties)})

    def edit_node(self, node_id: str, properties: dict[str, Any]):
        self._append_and_recompute({"type": "edit_node", "id": node_id, "properties": deepcopy(properties)})

    def delete_node(self, node_id: str):
        self._append_and_recompute({"type": "delete_node", "id": node_id})

    def add_edge(self, from_id: str, to_id: str, weight: float = 1.0):
        self._append_and_recompute({"type": "add_edge", "from": from_id, "to": to_id, "weight": float(weight)})

    def edit_edge(self, from_id: str, to_id: str, weight: float):
        self._append_and_recompute({"type": "edit_edge", "from": from_id, "to": to_id, "weight": float(weight)})

    def delete_edge(self, from_id: str, to_id: str):
        self._append_and_recompute({"type": "delete_edge", "from": from_id, "to": to_id})

    def _append_and_recompute(self, operation: dict[str, Any]):
        self._append_operation(operation)
        try:
            self._recompute_current_graph()
        except Exception:
            self._operations.pop()
            self._operation_counter -= 1
            self._recompute_current_graph()
            raise

    def _append_operation(self, operation: dict[str, Any]):
        operation["op_id"] = self._operation_counter
        self._operation_counter += 1
        self._operations.append(operation)

    def _recompute_current_graph(self):
        if self.original_graph is None:
            self.current_graph = None
            return

        working = self._clone_graph(self.original_graph)

        for operation in self._operations:
            self._apply_operation(working, operation)

        result = working

        for search_rule in self._searches:
            result = result.search(search_rule.query)
            # for node in result.nodes.values():
            #     node.data["highlight"] = True

        for rule in self._filters:
            result = result.filter(rule.query)

        self.current_graph = result

    def _apply_operation(self, graph: Graph, operation: dict[str, Any]):
        op_type = operation["type"]

        if op_type == "add_node":
            node_id = operation["id"]
            if node_id in graph.nodes:
                raise ValueError(f"Node '{node_id}' already exists.")
            graph.add_node(Node(identifier=node_id, data=deepcopy(operation["properties"])))
            return

        if op_type == "edit_node":
            node_id = operation["id"]
            if node_id not in graph.nodes:
                raise ValueError(f"Node '{node_id}' does not exist.")
            graph.nodes[node_id].data.update(deepcopy(operation["properties"]))
            return

        if op_type == "delete_node":
            node_id = operation["id"]
            if node_id not in graph.nodes:
                raise ValueError(f"Node '{node_id}' does not exist.")
            graph.remove_node(node_id)
            return

        if op_type == "add_edge":
            from_id = operation["from"]
            to_id = operation["to"]
            weight = operation["weight"]
            graph.add_edge(from_id, to_id, weight)
            return

        if op_type == "edit_edge":
            from_id = operation["from"]
            to_id = operation["to"]
            weight = operation["weight"]
            if from_id not in graph.nodes or to_id not in graph.outgoing.get(from_id, {}):
                raise ValueError(f"Edge from '{from_id}' to '{to_id}' does not exist.")
            graph.outgoing[from_id][to_id] = weight
            graph.incoming[to_id][from_id] = weight
            return

        if op_type == "delete_edge":
            from_id = operation["from"]
            to_id = operation["to"]
            graph.remove_edge(from_id, to_id)
            return

        raise ValueError(f"Unknown operation type '{op_type}'.")

    def _clone_graph(self, graph: Graph | None) -> Graph | None:
        if graph is None:
            return None
        clone = Graph(directed=graph.directed)
        for node_id, node in graph.nodes.items():
            clone.add_node(Node(identifier=node_id, data=deepcopy(node.data)))
        for from_id, targets in graph.outgoing.items():
            for to_id, weight in targets.items():
                if to_id in clone.nodes:
                    clone.add_edge(from_id, to_id, weight)
        return clone
