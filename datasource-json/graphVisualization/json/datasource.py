import json
from datetime import datetime, date

from graphVisualization.api.services.plugin import DataSourcePlugin
from graphVisualization.api.model.graphClass import Graph, Node


class JSONDataSource(DataSourcePlugin):

    MAX_NODES = 100000
    MAX_EDGES = 200000
    MAX_LIST_PREVIEW = 1000
    MAX_DEEP_SEARCH_ITEMS = 20
    MAX_SCHEMA_SAMPLE = 50
    MAX_NODE_ID_LENGTH = 80

    COMMON_WEIGHTS = [
        "weight",
        "value",
        "cost",
        "distance",
        "capacity"
    ]

    COMMON_SOURCE = [
        "source", "from", "src",
        "start", "parent", "u"
    ]

    COMMON_TARGET = [
        "target", "to", "dst",
        "end", "child", "v"
    ]

    NODE_COLLECTION_KEYS = [
        "nodes", "vertices", "items", "objects"
    ]

    EDGE_COLLECTION_KEYS = [
        "edges", "links", "relations", "connections"
    ]

    REFERENCE_KEYS = [
        "@ref", "ref", "reference", "$ref"
    ]

    POSSIBLE_ID_KEYS = [
        "@id", "id", "_id", "uuid", "key"
    ]

    POSSIBLE_LABEL_KEYS = [
        "name", "label", "title"
    ]

    POSSIBLE_DATE_FORMATS = [
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%d.%m.%Y.",
        "%d.%m.%Y",
        "%d-%m-%Y",
        "%d/%m/%Y"
    ]

    def name(self) -> str:
        return "Universal JSON Data Source"

    def identifier(self) -> str:
        return "json_datasource"

    def capabilities(self) -> dict:
        return {
            "file_format": "JSON",
            "universal_json_support": True,
            "supports_cycles": True,
            "supports_attributes": True,
            "supports_type_inference": True,
            "supports_structure_fallback": True
        }

   
    def _safe_strip(self, value):
        if value is None:
            return None
        return str(value).strip()

    def _parse_scalar_value(self, value):
        if value is None:
            return None

        if isinstance(value, (bool, int, float, date, datetime)):
            return value

        if not isinstance(value, str):
            return value

        text = value.strip()

        if text == "":
            return ""

        low = text.lower()

        if low == "true":
            return True
        if low == "false":
            return False

        negative = False
        numeric = text

        if numeric.startswith("-"):
            negative = True
            numeric = numeric[1:]

        if numeric.isdigit():
            try:
                result = int(text)
                return result
            except ValueError:
                pass

        try:
            if "." in text:
                return float(text)
        except ValueError:
            pass

        for fmt in self.POSSIBLE_DATE_FORMATS:
            try:
                parsed = datetime.strptime(text, fmt)
                if "H" in fmt or "M" in fmt or "S" in fmt:
                    return parsed
                return parsed.date()
            except ValueError:
                continue

        return text

    def _is_scalar(self, value):
        return isinstance(
            value,
            (str, int, float, bool, type(None), date, datetime)
        )

    def _looks_like_node_dict(self, item):
        if not isinstance(item, dict):
            return False

        for key in self.POSSIBLE_ID_KEYS + self.POSSIBLE_LABEL_KEYS:
            if key in item:
                return True

        scalar_count = 0
        for v in item.values():
            if self._is_scalar(v):
                scalar_count += 1

        return scalar_count > 0

    def _looks_like_edge_dict(self, item):
        if not isinstance(item, dict):
            return False

        for s in self.COMMON_SOURCE:
            for t in self.COMMON_TARGET:
                if s in item and t in item:
                    return True

        return False

    def _normalize_node_id(self, node_id):
        if node_id is None:
            return None

        node_id = str(node_id).strip()

        if not node_id:
            return None

        return node_id[:self.MAX_NODE_ID_LENGTH]

    def _build_edge_id(self, source, target, directed):
        if directed:
            return (source, target)
        return tuple(sorted([source, target]))

    def _extract_best_node_id(self, item, fallback=None):
        if isinstance(item, dict):
            for key in self.POSSIBLE_ID_KEYS:
                if key in item:
                    node_id = self._normalize_node_id(item.get(key))
                    if node_id:
                        return node_id

            for key in self.POSSIBLE_LABEL_KEYS:
                if key in item:
                    node_id = self._normalize_node_id(item.get(key))
                    if node_id:
                        return node_id

        if fallback is not None:
            return self._normalize_node_id(fallback)

        return None

    def _extract_reference_id(self, value):
        if isinstance(value, dict):
            for ref_key in self.REFERENCE_KEYS:
                if ref_key in value:
                    return self._normalize_node_id(value.get(ref_key))

            for id_key in self.POSSIBLE_ID_KEYS:
                if id_key in value and len(value) == 1:
                    return self._normalize_node_id(value.get(id_key))

        if isinstance(value, str):
            return self._normalize_node_id(value)

        return None

  
    def _set_node_attribute(self, node, key, value):
        parsed_value = self._parse_scalar_value(value)

        if hasattr(node, "attributes") and isinstance(node.attributes, dict):
            node.attributes[key] = parsed_value
            return

        if hasattr(node, "props") and isinstance(node.props, dict):
            node.props[key] = parsed_value
            return

        if hasattr(node, "data") and isinstance(node.data, dict):
            node.data[key] = parsed_value
            return

        try:
            setattr(node, key, parsed_value)
        except Exception:
            pass

    def _set_edge_attribute_if_possible(self, edge_obj, key, value):
        parsed_value = self._parse_scalar_value(value)

        if hasattr(edge_obj, "attributes") and isinstance(edge_obj.attributes, dict):
            edge_obj.attributes[key] = parsed_value
            return

        if hasattr(edge_obj, "props") and isinstance(edge_obj.props, dict):
            edge_obj.props[key] = parsed_value
            return

        if hasattr(edge_obj, "data") and isinstance(edge_obj.data, dict):
            edge_obj.data[key] = parsed_value
            return

        try:
            setattr(edge_obj, key, parsed_value)
        except Exception:
            pass

    def _get_or_create_node(self, graph, nodes, node_id):
        if len(nodes) >= self.MAX_NODES:
            return None

        node_id = self._normalize_node_id(node_id)

        if not node_id:
            return None

        if node_id not in nodes:
            node = Node(node_id)
            graph.add_node(node)
            nodes[node_id] = node

        return nodes[node_id]

    def _attach_attributes_to_node(
        self,
        graph,
        nodes,
        node_id,
        item,
        skip_keys=None
    ):
        if skip_keys is None:
            skip_keys = set()

        node = self._get_or_create_node(graph, nodes, node_id)
        if node is None or not isinstance(item, dict):
            return

        for key, value in item.items():
            if key in skip_keys:
                continue

            if self._is_scalar(value):
                self._set_node_attribute(node, key, value)

    def _add_edge(
        self,
        graph,
        source,
        target,
        directed,
        seen_edges,
        weight=1.0,
        edge_attrs=None
    ):
        if source is None or target is None:
            return False

        source = self._normalize_node_id(source)
        target = self._normalize_node_id(target)

        if not source or not target:
            return False

        edge_id = self._build_edge_id(source, target, directed)

        if edge_id in seen_edges:
            return False

        seen_edges.add(edge_id)

        created_edge = None

        try:
            created_edge = graph.add_edge(source, target, weight)
        except TypeError:
            created_edge = graph.add_edge(source, target)

        if edge_attrs and created_edge is not None:
            for k, v in edge_attrs.items():
                self._set_edge_attribute_if_possible(created_edge, k, v)

        return True

    def _detect_relation_keys(self, edges):
        sample = edges[:self.MAX_SCHEMA_SAMPLE]

        for e in sample:
            if not isinstance(e, dict):
                continue

            for s in self.COMMON_SOURCE:
                for t in self.COMMON_TARGET:
                    if s in e and t in e:
                        return s, t

        return None, None

    def _detect_nodes_edges_schema(self, data):
        if not isinstance(data, dict):
            return None, None

        nodes_candidate = None
        edges_candidate = None

        for key in self.NODE_COLLECTION_KEYS:
            if key in data and isinstance(data[key], list):
                nodes_candidate = data[key]
                break

        for key in self.EDGE_COLLECTION_KEYS:
            if key in data and isinstance(data[key], list):
                edges_candidate = data[key]
                break

        if nodes_candidate is not None or edges_candidate is not None:
            return nodes_candidate, edges_candidate

        return None, None

    def _find_edges_candidate(self, data):
        for key in self.EDGE_COLLECTION_KEYS:
            if key in data and isinstance(data[key], list):
                return data[key]

        best_candidate = None

        for value in data.values():
            if not isinstance(value, list) or not value:
                continue

            edge_like_count = 0

            limit = min(len(value), self.MAX_SCHEMA_SAMPLE)
            for item in value[:limit]:
                if self._looks_like_edge_dict(item):
                    edge_like_count += 1

            if edge_like_count > 0:
                return value

            if best_candidate is None:
                best_candidate = value

        return best_candidate

    def _find_nodes_candidate(self, data):
        for key in self.NODE_COLLECTION_KEYS:
            if key in data and isinstance(data[key], list):
                return data[key]

        for value in data.values():
            if not isinstance(value, list) or not value:
                continue

            node_like_count = 0
            limit = min(len(value), self.MAX_SCHEMA_SAMPLE)

            for item in value[:limit]:
                if self._looks_like_node_dict(item):
                    node_like_count += 1

            if node_like_count > 0:
                return value

        return None

    def _find_edges_deep(self, data, depth=0, max_depth=6):
        if depth > max_depth:
            return None

        if isinstance(data, dict):
            nodes_candidate, edges_candidate = self._detect_nodes_edges_schema(data)
            if edges_candidate:
                return edges_candidate

            candidate = self._find_edges_candidate(data)
            if candidate:
                return candidate

            for value in data.values():
                result = self._find_edges_deep(
                    value,
                    depth + 1,
                    max_depth
                )
                if result:
                    return result

        elif isinstance(data, list):
            limit = min(len(data), self.MAX_DEEP_SEARCH_ITEMS)

            for i in range(limit):
                result = self._find_edges_deep(
                    data[i],
                    depth + 1,
                    max_depth
                )
                if result:
                    return result

        return None


    def _extract_edge_weight(self, edge_data, weight_key):
        weight = None

        for w in self.COMMON_WEIGHTS:
            if w in edge_data:
                weight = edge_data[w]
                break

        if weight is None:
            weight = edge_data.get(weight_key, 1.0)

        try:
            return float(str(weight).strip())
        except (TypeError, ValueError):
            return 1.0

    def _build_explicit_graph(
        self,
        graph,
        nodes,
        nodes_data,
        edges_data,
        directed,
        weight_key
    ):
        seen_edges = set()
        edge_count = 0

        if isinstance(nodes_data, list):
            for index, item in enumerate(nodes_data):
                if len(nodes) >= self.MAX_NODES:
                    break

                if not isinstance(item, dict):
                    continue

                node_id = self._extract_best_node_id(item, fallback=f"node_{index}")
                node = self._get_or_create_node(graph, nodes, node_id)
                if node is None:
                    continue

                self._attach_attributes_to_node(
                    graph,
                    nodes,
                    node_id,
                    item,
                    skip_keys=set()
                )

        if not isinstance(edges_data, list) or not edges_data:
            return 0

        source_key, target_key = self._detect_relation_keys(edges_data)

        if not source_key or not target_key:
            return 0

        for e in edges_data:
            if edge_count >= self.MAX_EDGES:
                print("Edge limit reached")
                break

            if not isinstance(e, dict):
                continue

            source = e.get(source_key)
            target = e.get(target_key)

            source = self._normalize_node_id(source)
            target = self._normalize_node_id(target)

            if source is None or target is None:
                continue

            source_node = self._get_or_create_node(graph, nodes, source)
            target_node = self._get_or_create_node(graph, nodes, target)

            if source_node is None or target_node is None:
                continue

            skip_keys = {
                source_key,
                target_key
            }

            self._attach_attributes_to_node(
                graph,
                nodes,
                source,
                e,
                skip_keys=skip_keys
            )
            self._attach_attributes_to_node(
                graph,
                nodes,
                target,
                e,
                skip_keys=skip_keys
            )

            weight = self._extract_edge_weight(e, weight_key)

            edge_attrs = {}
            for k, v in e.items():
                if k in (source_key, target_key):
                    continue
                if k in self.COMMON_WEIGHTS or k == weight_key:
                    continue
                if self._is_scalar(v):
                    edge_attrs[k] = v

            if self._add_edge(
                graph,
                source,
                target,
                directed,
                seen_edges,
                weight=weight,
                edge_attrs=edge_attrs
            ):
                edge_count += 1

        print("\nJSON DataSource statistics:")
        print("Mode: EXPLICIT GRAPH")
        print("Relation:", source_key, "->", target_key)
        print("Nodes:", len(graph.nodes))
        print("Edges:", edge_count)

        return edge_count

    def _build_structure_graph(
        self,
        graph,
        data,
        parent_id="root",
        nodes=None,
        seen_edges=None,
        current_edge_count=0,
        path_to_id=None
    ):
        if nodes is None:
            nodes = {}

        if seen_edges is None:
            seen_edges = set()

        if path_to_id is None:
            path_to_id = {}

        if len(nodes) >= self.MAX_NODES:
            return current_edge_count

        if current_edge_count >= self.MAX_EDGES:
            return current_edge_count

        parent_node = self._get_or_create_node(graph, nodes, parent_id)
        if parent_node is None:
            return current_edge_count

        path_to_id[parent_id] = parent_id

        if isinstance(data, dict):
            current_real_id = None

            for id_key in self.POSSIBLE_ID_KEYS:
                if id_key in data:
                    current_real_id = self._normalize_node_id(data[id_key])
                    if current_real_id:
                        real_node = self._get_or_create_node(graph, nodes, current_real_id)
                        if real_node is not None:
                            self._attach_attributes_to_node(
                                graph,
                                nodes,
                                current_real_id,
                                data,
                                skip_keys=set()
                            )

                            if parent_id != current_real_id:
                                added = self._add_edge(
                                    graph,
                                    parent_id,
                                    current_real_id,
                                    True,
                                    seen_edges,
                                    weight=1.0
                                )
                                if added:
                                    current_edge_count += 1

                            parent_id = current_real_id
                            parent_node = real_node
                            path_to_id[parent_id] = current_real_id
                    break

            for key, value in data.items():
                if current_edge_count >= self.MAX_EDGES:
                    return current_edge_count

                if self._is_scalar(value):
                    self._set_node_attribute(parent_node, key, value)
                    continue

                if key in self.REFERENCE_KEYS:
                    ref_id = self._extract_reference_id(value)
                    if ref_id:
                        target_node = self._get_or_create_node(graph, nodes, ref_id)
                        if target_node is not None:
                            added = self._add_edge(
                                graph,
                                parent_id,
                                ref_id,
                                True,
                                seen_edges,
                                weight=1.0,
                                edge_attrs={"relation": key}
                            )
                            if added:
                                current_edge_count += 1
                    continue

                if key not in self.POSSIBLE_ID_KEYS and self._is_scalar(value):
                    maybe_ref = self._normalize_node_id(value)
                    if maybe_ref and maybe_ref in nodes:
                        added = self._add_edge(
                            graph,
                            parent_id,
                            maybe_ref,
                            True,
                            seen_edges,
                            weight=1.0,
                            edge_attrs={"relation": key}
                        )
                        if added:
                            current_edge_count += 1
                        continue

                child_id = f"{parent_id}.{key}"

                child_node = self._get_or_create_node(graph, nodes, child_id)
                if child_node is None:
                    continue

                self._set_node_attribute(child_node, "name", key)
                self._set_node_attribute(child_node, "kind", "object" if isinstance(value, dict) else "list")

                added = self._add_edge(
                    graph,
                    parent_id,
                    child_id,
                    True,
                    seen_edges,
                    weight=1.0,
                    edge_attrs={"relation": key}
                )
                if added:
                    current_edge_count += 1

                current_edge_count = self._build_structure_graph(
                    graph,
                    value,
                    child_id,
                    nodes,
                    seen_edges,
                    current_edge_count,
                    path_to_id
                )

        elif isinstance(data, list):
            limit = min(len(data), self.MAX_LIST_PREVIEW)

            for i in range(limit):
                if current_edge_count >= self.MAX_EDGES:
                    return current_edge_count

                child_id = f"{parent_id}[{i}]"

                child_node = self._get_or_create_node(graph, nodes, child_id)
                if child_node is None:
                    continue

                self._set_node_attribute(child_node, "index", i)

                added = self._add_edge(
                    graph,
                    parent_id,
                    child_id,
                    True,
                    seen_edges,
                    weight=1.0,
                    edge_attrs={"relation": "item"}
                )
                if added:
                    current_edge_count += 1

                current_edge_count = self._build_structure_graph(
                    graph,
                    data[i],
                    child_id,
                    nodes,
                    seen_edges,
                    current_edge_count,
                    path_to_id
                )

        else:
            value = self._parse_scalar_value(data)
            leaf_value = str(value)

            if len(leaf_value) > 60:
                leaf_value = leaf_value[:60]

            leaf_id = f"{parent_id}:{leaf_value}"

            leaf_node = self._get_or_create_node(graph, nodes, leaf_id)
            if leaf_node is not None:
                self._set_node_attribute(leaf_node, "value", value)

                added = self._add_edge(
                    graph,
                    parent_id,
                    leaf_id,
                    True,
                    seen_edges,
                    weight=1.0,
                    edge_attrs={"relation": "value"}
                )
                if added:
                    current_edge_count += 1

        return current_edge_count

    def _build_nested_object_graph(
        self,
        graph,
        data,
        nodes,
        directed,
        weight_key
    ):
        seen_edges = set()
        edge_count = 0

        def walk(obj, parent_node_id=None, relation_name=None, path="root"):
            nonlocal edge_count

            if edge_count >= self.MAX_EDGES:
                return None

            if len(nodes) >= self.MAX_NODES:
                return None

            if self._is_scalar(obj):
                value_str = str(obj)
                if len(value_str) > 40:
                    value_str = value_str[:40]

                scalar_node_id = f"{path}:{value_str}"
                scalar_node = self._get_or_create_node(graph, nodes, scalar_node_id)
                if scalar_node is None:
                    return None

                self._set_node_attribute(scalar_node, "value", obj)

                if parent_node_id is not None and edge_count < self.MAX_EDGES:
                    added = self._add_edge(
                        graph,
                        parent_node_id,
                        scalar_node_id,
                        directed,
                        seen_edges,
                        weight=1.0,
                        edge_attrs={"relation": relation_name or "value"}
                    )
                    if added:
                        edge_count += 1

                return scalar_node_id

            if isinstance(obj, list):
                list_node_id = path
                list_node = self._get_or_create_node(graph, nodes, list_node_id)
                if list_node is None:
                    return None

                self._set_node_attribute(list_node, "kind", "list")

                if parent_node_id is not None and edge_count < self.MAX_EDGES:
                    added = self._add_edge(
                        graph,
                        parent_node_id,
                        list_node_id,
                        directed,
                        seen_edges,
                        weight=1.0,
                        edge_attrs={"relation": relation_name or "list"}
                    )
                    if added:
                        edge_count += 1

                limit = min(len(obj), self.MAX_LIST_PREVIEW)
                for i in range(limit):
                    walk(
                        obj[i],
                        parent_node_id=list_node_id,
                        relation_name=f"item_{i}",
                        path=f"{path}[{i}]"
                    )
                return list_node_id

            if isinstance(obj, dict):
                node_id = self._extract_best_node_id(obj, fallback=path[:self.MAX_NODE_ID_LENGTH])
                node = self._get_or_create_node(graph, nodes, node_id)
                if node is None:
                    return None

                self._attach_attributes_to_node(
                    graph,
                    nodes,
                    node_id,
                    obj,
                    skip_keys=set()
                )

                if parent_node_id is not None and edge_count < self.MAX_EDGES:
                    added = self._add_edge(
                        graph,
                        parent_node_id,
                        node_id,
                        directed,
                        seen_edges,
                        weight=1.0,
                        edge_attrs={"relation": relation_name or "child"}
                    )
                    if added:
                        edge_count += 1

                for ref_key in self.REFERENCE_KEYS:
                    if ref_key in obj and edge_count < self.MAX_EDGES:
                        ref_id = self._extract_reference_id(obj.get(ref_key))
                        if ref_id:
                            self._get_or_create_node(graph, nodes, ref_id)
                            added = self._add_edge(
                                graph,
                                node_id,
                                ref_id,
                                directed,
                                seen_edges,
                                weight=1.0,
                                edge_attrs={"relation": ref_key}
                            )
                            if added:
                                edge_count += 1

                for key, value in obj.items():
                    if key in self.POSSIBLE_ID_KEYS:
                        continue

                    if key in self.REFERENCE_KEYS:
                        continue

                    if self._is_scalar(value):
                        ref_id = self._looks_like_reference(value, nodes)

                        if key not in self.COMMON_WEIGHTS and ref_id:
                            added = self._add_edge(
                                graph,
                                node_id,
                                ref_id,
                                directed,
                                seen_edges,
                                weight=1.0,
                                edge_attrs={"relation": key}
                            )
                            if added:
                                edge_count += 1
                            continue

                    child_path = f"{node_id}.{key}"
                    walk(
                        value,
                        parent_node_id=node_id,
                        relation_name=key,
                        path=child_path
                    )

                return node_id

            return None

        walk(data)

        print("\nJSON DataSource statistics:")
        print("Mode: NESTED OBJECT GRAPH")
        print("Nodes:", len(graph.nodes))
        print("Edges:", edge_count)

        return edge_count

   
    def load(self, **kwargs) -> Graph:
        file_path = kwargs.get("file_path")

        if not file_path:
            raise ValueError("file_path required")

        directed = kwargs.get("directed", True)
        weight_key = kwargs.get("weight_key", "weight")
        max_depth = kwargs.get("max_depth", 6)

        graph = Graph(directed=directed)
        nodes = {}

        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        if self._looks_like_configuration_json(data):
            print("\nDetected CONFIGURATION JSON → using STRUCTURE mode")

            seen_edges = set()
            edge_count = self._build_structure_graph(
                graph,
                data,
                "root",
                nodes,
                seen_edges,
                0,
                {}
            )

            return graph

        if isinstance(data, list):
            all_edges = True
            all_nodes = True

            limit = min(len(data), self.MAX_SCHEMA_SAMPLE)
            for item in data[:limit]:
                if not self._looks_like_edge_dict(item):
                    all_edges = False
                if not self._looks_like_node_dict(item):
                    all_nodes = False

            if all_edges:
                data = {"edges": data}
            elif all_nodes:
                data = {"nodes": data}
            else:
                data = {"root": data}

        explicit_nodes, explicit_edges = self._detect_nodes_edges_schema(data)

        if explicit_edges:
            edge_count = self._build_explicit_graph(
                graph,
                nodes,
                explicit_nodes,
                explicit_edges,
                directed,
                weight_key
            )

            if edge_count > 0:
                return graph

        edges = self._find_edges_deep(data, depth=0, max_depth=max_depth)

        if edges:
            edge_count = self._build_explicit_graph(
                graph,
                nodes,
                None,
                edges,
                directed,
                weight_key
            )

            if edge_count > 0:
                return graph

        nested_edge_count = self._build_nested_object_graph(
            graph,
            data,
            nodes,
            directed,
            weight_key
        )

        if nested_edge_count > 0 or len(graph.nodes) > 0:
            return graph

        print("\nSwitching to STRUCTURE GRAPH")

        seen_edges = set()
        edge_count = self._build_structure_graph(
            graph,
            data,
            "root",
            nodes,
            seen_edges,
            0,
            {}
        )

        print("\nJSON DataSource statistics:")
        print("Mode: STRUCTURE")
        print("Nodes:", len(graph.nodes))
        print("Edges:", edge_count)

        return graph
    

    def _looks_like_reference(self, value, nodes):
        if isinstance(value, str):
            value = self._normalize_node_id(value)
            if value and value in nodes:
                return value

        if isinstance(value, dict):
            for k in self.POSSIBLE_ID_KEYS:
                if k in value:
                    ref = self._normalize_node_id(value[k])
                    if ref and ref in nodes:
                        return ref

        return None

    def _looks_like_configuration_json(self, data):
        if not isinstance(data, dict):
            return False

        config_keys = {
            "$schema",
            "version",
            "projects",
            "dependencies",
            "devDependencies",
            "scripts",
            "compilerOptions"
        }

        match_count = 0

        for key in config_keys:
            if key in data:
                match_count += 1

        return match_count >= 2
