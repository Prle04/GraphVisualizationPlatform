import json

from graphVisualization.api.services.plugin import DataSourcePlugin
from graphVisualization.api.model.graphClass import Graph, Node


class JSONDataSource(DataSourcePlugin):

    def name(self) -> str:
        return "JSON Data Source"

    def identifier(self) -> str:
        return "json_datasource"

 
    def capabilities(self) -> dict:
        return {
            "file_format": "JSON",
            "auto_detection": True,
            "schema_inference": True,
            "supports_nodes": True,
            "supports_edges": True,
            "supports_weights": True,
            "supports_attributes": True,
            "cyclic_graphs": True,
            "directed_graphs": True,
            "large_dataset_optimized": True
        }
    
    
    def _detect_relation_keys(self, edges):
        pair_counter = {}

        scan_limit = min(len(edges), 50)

        for e in edges[:scan_limit]:

            if not isinstance(e, dict):
                continue

            string_fields = [
                k for k, v in e.items()
                if isinstance(v, str)
            ]

            for i in range(len(string_fields)):
                for j in range(len(string_fields)):
                    if i == j:
                        continue

                    pair = (string_fields[i], string_fields[j])

                    pair_counter[pair] = pair_counter.get(pair, 0) + 1

        if not pair_counter:
            return None, None

        best_pair = max(pair_counter, key=pair_counter.get)

        return best_pair

    def load(self, **kwargs) -> Graph:

        file_path = kwargs.get("file_path")

        if not file_path:
            raise ValueError("file_path is required")

        nodes_key = kwargs.get("nodes_key", "nodes")
        edges_key = kwargs.get("edges_key", "edges")

        node_id_key = kwargs.get("node_id_key", "id")

        source_key = kwargs.get("source_key")
        target_key = kwargs.get("target_key")

        weight_key = kwargs.get("weight_key", "weight")

        directed = kwargs.get("directed", True)

        graph = Graph(directed=directed)

        nodes = {}

       
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            data = {edges_key: data}

        
        for n in data.get(nodes_key, []):

            node_id = n.get(node_id_key)

            if node_id is None:
                continue

            node_data = {
                k: v for k, v in n.items()
                if k != node_id_key
            }

            node = Node(node_id, data=node_data)

            graph.add_node(node)
            nodes[node_id] = node

        edges = data.get(edges_key, [])

        if not edges:
            raise ValueError("Dataset does not contain edges.")

        sample = None

        for e in edges:
            if isinstance(e, dict) and e:
                sample = e
                break

        if sample is None:
            raise ValueError("No valid edge objects found.")

        if source_key is None or target_key is None:

            source_key, target_key = self._detect_relation_keys(edges)

            if source_key is None:
                raise ValueError(
                    "Could not infer edge endpoints automatically."
                )

        add_node = graph.add_node
        add_edge = graph.add_edge

        edge_count = 0
        skipped_edges = 0

      
        for e in edges:

            if not isinstance(e, dict):
                skipped_edges += 1
                continue

            source = e.get(source_key)
            target = e.get(target_key)

            if source is None or target is None:
                skipped_edges += 1
                continue

            weight = e.get(weight_key, 1.0)

            edge_attributes = {
                k: v for k, v in e.items()
                if k not in (source_key, target_key)
            }

            if source not in nodes:
                node = Node(source)
                add_node(node)
                nodes[source] = node

            if target not in nodes:
                node = Node(target)
                add_node(node)
                nodes[target] = node

            add_edge(source, target, weight)

            edge_count += 1

       
        print("\nJSON DataSource statistics:")
        print("Detected relation:", source_key, "->", target_key)
        print("Plugin capabilities:", self.capabilities())
        print("Nodes loaded:", len(graph.nodes))
        print("Edges loaded:", edge_count)
        print("Skipped edges:", skipped_edges)
        print("Directed graph:", graph.directed)

        return graph