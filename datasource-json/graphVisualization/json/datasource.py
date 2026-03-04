import json

from graphVisualization.api.services.plugin import DataSourcePlugin
from graphVisualization.api.model.graphClass import Graph, Node


class JSONDataSource(DataSourcePlugin):

    MAX_NODES = 100000
    MAX_EDGES = 200000

    COMMON_WEIGHTS = [
        "weight",
        "value",
        "cost",
        "distance",
        "capacity"
    ]

    def name(self) -> str:
        return "Universal JSON Data Source"

    def identifier(self) -> str:
        return "json_datasource"

    def capabilities(self) -> dict:
        return {
            "file_format": "JSON",
            "universal_json_support": True
        }


    def _get_or_create_node(self, graph, nodes, node_id):

        if len(nodes) >= self.MAX_NODES:
            return None

        node_id = str(node_id).strip()

        if not node_id:
            return None

        if node_id not in nodes:
            node = Node(node_id)
            graph.add_node(node)
            nodes[node_id] = node

        return nodes[node_id]

   
    def _detect_relation_keys(self, edges):

        COMMON_SOURCE = [
            "source", "from", "src",
            "start", "parent", "u"
        ]

        COMMON_TARGET = [
            "target", "to", "dst",
            "end", "child", "v"
        ]

        sample = edges[:50]

        for e in sample:

            if not isinstance(e, dict):
                continue

            for s in COMMON_SOURCE:
                for t in COMMON_TARGET:
                    if s in e and t in e:
                        return s, t

        counter = {}

        for e in sample:

            if not isinstance(e, dict):
                continue

            keys = list(e.keys())

            for i in range(len(keys)):
                for j in range(len(keys)):

                    if i == j:
                        continue

                    pair = (keys[i], keys[j])
                    counter[pair] = counter.get(pair, 0) + 1

        if not counter:
            return None, None

        return max(counter, key=counter.get)
    

    def _detect_nodes_edges_schema(self, data):

        if not isinstance(data, dict):
            return None

        if (
            "edges" in data
            and isinstance(data["edges"], list)
            and (
                "nodes" in data
                or "vertices" in data
            )
        ):
            return data["edges"]

        return None


    def _find_edges_candidate(self, data):

        PREFERRED_EDGE_KEYS = [
            "edges",
            "links",
            "relations",
            "connections"
        ]

        for key in PREFERRED_EDGE_KEYS:
            if key in data and isinstance(data[key], list):
                return data[key]

        for v in data.values():
            if isinstance(v, list):
                return v

        return None

  
    def _build_structure_graph(
        self,
        graph,
        data,
        parent_id="root",
        nodes=None
    ):

        if nodes is None:
            nodes = {}

        if len(nodes) >= self.MAX_NODES:
            return

        self._get_or_create_node(graph, nodes, parent_id)

        if isinstance(data, dict):

            for key, value in data.items():

                child_id = f"{parent_id}.{key}"

                if self._get_or_create_node(
                        graph, nodes, child_id):

                    graph.add_edge(parent_id, child_id)

                    self._build_structure_graph(
                        graph,
                        value,
                        child_id,
                        nodes
                    )

        elif isinstance(data, list):

            limit = min(len(data), 1000)

            for i in range(limit):

                child_id = f"{parent_id}[{i}]"

                if self._get_or_create_node(
                        graph, nodes, child_id):

                    graph.add_edge(parent_id, child_id)

                    self._build_structure_graph(
                        graph,
                        data[i],
                        child_id,
                        nodes
                    )

        else:
            value = str(data)

            if len(value) > 30:
                value = value[:30]

            leaf_id = f"{parent_id}:{value}"

            if self._get_or_create_node(
                    graph, nodes, leaf_id):

                graph.add_edge(parent_id, leaf_id)

    def _find_edges_deep(self, data, depth=0, max_depth=6):

        if depth > max_depth:
            return None

        if isinstance(data, dict):

            schema_edges = self._detect_nodes_edges_schema(data)
            if schema_edges:
                return schema_edges

            for value in data.values():

                result = self._find_edges_deep(
                    value,
                    depth + 1,
                    max_depth
                )

                if result:
                    return result

            candidate = self._find_edges_candidate(data)
            if candidate:
                return candidate

        elif isinstance(data, list):

            limit = min(len(data), 20)

            for i in range(limit):

                result = self._find_edges_deep(
                    data[i],
                    depth + 1,
                    max_depth
                )

                if result:
                    return result

        return None
  
    def load(self, **kwargs) -> Graph:

        file_path = kwargs.get("file_path")

        if not file_path:
            raise ValueError("file_path required")

        directed = kwargs.get("directed", True)
        weight_key = kwargs.get("weight_key", "weight")

        graph = Graph(directed=directed)
        nodes = {}

        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            data = {"edges": data}

     
        edges = self._find_edges_deep(data)

        if edges:

            source_key, target_key = \
                self._detect_relation_keys(edges)

            if source_key and target_key:

                edge_count = 0
                seen_edges = set()

                for e in edges:

                    if edge_count >= self.MAX_EDGES:
                        print("Edge limit reached")
                        break

                    if not isinstance(e, dict):
                        continue

                    source = e.get(source_key)
                    target = e.get(target_key)

                    if source is None or target is None:
                        continue

                    weight = None

                    

                        
                    for w in self.COMMON_WEIGHTS:
                        if w in e:
                            weight = e[w]
                            break

                    if weight is None:
                        weight = e.get(weight_key, 1.0)

                    try:
                        weight = float(str(weight).strip())
                    except (TypeError, ValueError):
                        weight = 1.0

                    if not self._get_or_create_node(
                            graph, nodes, source):
                        continue

                    if not self._get_or_create_node(
                            graph, nodes, target):
                        continue

                    source = str(source).strip()
                    target = str(target).strip()

                    if source == target:
                        continue
                    edge_id = (source, target)

                    if edge_id in seen_edges:
                        continue

                    seen_edges.add(edge_id)

                    graph.add_edge(
                        source,
                        target,
                        weight
                    )

                    edge_count += 1

                print("\nJSON DataSource statistics:")
                print("Mode: AUTO GRAPH")
                print("Relation:", source_key, "->", target_key)
                print("Nodes:", len(graph.nodes))
                print("Edges:", edge_count)

                return graph

      
        print("\nSwitching to STRUCTURE GRAPH")

        self._build_structure_graph(
            graph,
            data,
            "root",
            nodes
        )

        print("\nJSON DataSource statistics:")
        print("Mode: STRUCTURE")
        print("Nodes:", len(graph.nodes))

        return graph