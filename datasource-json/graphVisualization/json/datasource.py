import json

from graphVisualization.api.services.plugin import DataSourcePlugin
from graphVisualization.api.model.graphClass import Graph, Node


class JSONDataSource(DataSourcePlugin):

    def name(self) -> str:
        return "JSON Data Source"

    def identifier(self) -> str:
        return "json_datasource"

    def load(self, **kwargs) -> Graph:

        file_path = kwargs.get("file_path")

        if not file_path:
            raise ValueError("file_path is required")

        graph = Graph(directed=True)

        nodes = {}

        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        # očekujemo:
        # {
        #   "nodes": [],
        #   "edges": []
        # }

        for n in data.get("nodes", []):

            node_id = n["id"]

            node = Node(node_id, data=n.get("data", {}))
            graph.add_node(node)

            nodes[node_id] = node

        for e in data.get("edges", []):

            source = e["source"]
            target = e["target"]
            weight = e.get("weight", 1.0)

            graph.add_edge(source, target, weight)

        return graph