import csv

from graphVisualization.api.services.plugin import DataSourcePlugin
from graphVisualization.api.model.graphClass import Graph, Node


class CSVDataSource(DataSourcePlugin):

    def name(self) -> str:
        return "CSV Data Source"

    def identifier(self) -> str:
        return "csv_datasource"

    def load(self, **kwargs) -> Graph:

        file_path = kwargs.get("file_path")
        source_column = kwargs.get("source_column")
        target_column = kwargs.get("target_column")

        if not file_path:
            raise ValueError("file_path is required")

        graph = Graph(directed=True)

        nodes = {}

        with open(file_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:

                source = row[source_column]
                target = row[target_column]

                # add source node
                if source not in nodes:
                    node = Node(source)
                    graph.add_node(node)
                    nodes[source] = node

                # add target node
                if target not in nodes:
                    node = Node(target)
                    graph.add_node(node)
                    nodes[target] = node

                graph.add_edge(source, target)

        return graph