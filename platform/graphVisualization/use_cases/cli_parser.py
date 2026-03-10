from graphVisualization.api.model.graphClass import Graph, Node


class CLIParser:

    def execute(self, command: str, graph: Graph) -> tuple[Graph, str]:
        """
        Izvrsava komandu nad grafom.
        Vraca (graph, output_message)
        """
        if graph is None:
            return graph, "Error: No graph loaded."

        parts = command.strip().split()
        if not parts:
            return graph, ""

        cmd = parts[0].lower()

        try:
            if cmd == "create":
                return self._create(parts, graph)
            elif cmd == "edit":
                return self._edit(parts, graph)
            elif cmd == "delete":
                return self._delete(parts, graph)
            elif cmd == "search":
                return self._search(parts, graph)
            elif cmd == "filter":
                return self._filter(parts, graph)
            elif cmd == "show":
                return self._show(parts, graph)
            elif cmd == "clear":
                return self._clear(parts,graph)
            elif cmd == "help":
                return graph, self._help()
            else:
                return graph, f"Error: Unknown command '{cmd}'. Type 'help' for available commands."
        except Exception as e:
            return graph, f"Error: {str(e)}"

   
    def _create(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        if len(parts) < 2:
            return graph, "Error: Expected 'create node' or 'create edge'"

        target = parts[1].lower()

        if target == "node":
            return self._create_node(parts, graph)
        elif target == "edge":
            return self._create_edge(parts, graph)
        else:
            return graph, f"Error: Unknown target '{target}'. Use 'node' or 'edge'."

    def _create_node(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        node_id, properties = self._parse_id_and_properties(parts[2:])
        if node_id is None:
            return graph, "Error: Missing --id parameter."
        if node_id in graph.nodes:
            return graph, f"Error: Node '{node_id}' already exists."
        node = Node(identifier=node_id, data=properties)
        graph.add_node(node)
        return graph, f"Node '{node_id}' created with properties: {properties}"

    def _create_edge(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        node_id, properties = self._parse_id_and_properties(parts[2:])
        from_id = self._parse_param(parts[2:], "--from")
        to_id = self._parse_param(parts[2:], "--to")
        weight = float(self._parse_param(parts[2:], "--weight") or 1.0)

        if from_id is None or to_id is None:
            return graph, "Error: Missing --from or --to parameter."
        if from_id not in graph.nodes:
            return graph, f"Error: Node '{from_id}' does not exist."
        if to_id not in graph.nodes:
            return graph, f"Error: Node '{to_id}' does not exist."

        graph.add_edge(from_id, to_id, weight)
        return graph, f"Edge from '{from_id}' to '{to_id}' created."

  
    def _edit(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        if len(parts) < 2:
            return graph, "Error: Expected 'edit node' or 'edit edge'"

        target = parts[1].lower()

        if target == "node":
            node_id, properties = self._parse_id_and_properties(parts[2:])
            if node_id is None:
                return graph, "Error: Missing --id parameter."
            if node_id not in graph.nodes:
                return graph, f"Error: Node '{node_id}' does not exist."
            graph.nodes[node_id].data.update(properties)
            return graph, f"Node '{node_id}' updated with: {properties}"

        elif target == "edge":
            from_id = self._parse_param(parts[2:], "--from")
            to_id = self._parse_param(parts[2:], "--to")
            weight = self._parse_param(parts[2:], "--weight")

            if from_id is None or to_id is None:
                return graph, "Error: Missing --from or --to parameter."
            if from_id not in graph.nodes or to_id not in graph.outgoing.get(from_id, {}):
                return graph, f"Error: Edge from '{from_id}' to '{to_id}' does not exist."

            if weight is not None:
                graph.outgoing[from_id][to_id] = float(weight)
                graph.incoming[to_id][from_id] = float(weight)
                return graph, f"Edge from '{from_id}' to '{to_id}' weight updated to {weight}."

            return graph, "Error: Nothing to update. Use --weight."

        return graph, f"Error: Unknown target '{target}'."

    def _delete(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        if len(parts) < 2:
            return graph, "Error: Expected 'delete node' or 'delete edge'"

        target = parts[1].lower()

        if target == "node":
            node_id, _ = self._parse_id_and_properties(parts[2:])
            if node_id is None:
                return graph, "Error: Missing --id parameter."
            if node_id not in graph.nodes:
                return graph, f"Error: Node '{node_id}' does not exist."

            has_edges = (
                len(graph.outgoing.get(node_id, {})) > 0 or
                len(graph.incoming.get(node_id, {})) > 0
            )
            if has_edges:
                return graph, f"Error: Node '{node_id}' has edges. Delete edges first."

            graph.remove_node(node_id)
            return graph, f"Node '{node_id}' deleted."

        elif target == "edge":
            from_id = self._parse_param(parts[2:], "--from")
            to_id = self._parse_param(parts[2:], "--to")

            if from_id is None or to_id is None:
                return graph, "Error: Missing --from or --to parameter."

            graph.remove_edge(from_id, to_id)
            return graph, f"Edge from '{from_id}' to '{to_id}' deleted."

        return graph, f"Error: Unknown target '{target}'."

    def _search(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        if len(parts) < 2:
            return graph, "Error: Expected 'search <query>'"
        query = " ".join(parts[1:]).strip("'\"")
        result = graph.search(query)
        if not result.nodes:
            return graph, f"No nodes found matching '{query}'."
        
        for node in result.nodes.values():
            node.data["highlight"] = True
            
        node_ids = list(result.nodes.keys())
        return graph, f"Found {len(node_ids)} node(s): {', '.join(node_ids)}"

    def _filter(self, parts: list, graph: Graph) -> tuple[Graph, str]:
        if len(parts) < 2:
            return graph, "Error: Expected 'filter <attribute> <operator> <value>'"
        query = " ".join(parts[1:]).strip("'\"")
        result = graph.filter(query)
        if not result.nodes:
            return graph, f"No nodes match filter '{query}'."
        node_ids = list(result.nodes.keys())
        return graph, f"Filter matched {len(node_ids)} node(s): {', '.join(node_ids)}"
    

    def _show(self, parts: list, graph: Graph) -> tuple[Graph, str]:

        if len(parts) < 2:
            return graph, "Error: Expected 'show nodes', 'show edges', or 'show node <id>'"

        target = parts[1].lower()

        
        if target == "nodes":

            if not graph.nodes:
                return graph, "No nodes in graph."

            nodes = "\n".join(graph.nodes.keys())
            return graph, f"Nodes:\n{nodes}"

       
        elif target == "edges":

            edges = [
                f"{src} -> {dst} (weight={weight})"
                for src, targets in graph.outgoing.items()
                for dst, weight in targets.items()
            ]

            if not edges:
                return graph, "No edges in graph."

            return graph, "Edges:\n" + "\n".join(edges)

        
        elif target == "node":

            if len(parts) < 3:
                return graph, "Error: Expected 'show node <id>'"

            node_id = parts[2]

            if node_id not in graph.nodes:
                return graph, f"Error: Node '{node_id}' does not exist."

            node = graph.nodes[node_id]

            if not node.data:
                return graph, f"Node '{node_id}' has no properties."

            properties = "\n".join(
                f"{k}: {v}" for k, v in node.data.items()
            )

            return graph, f"Node {node_id}\n{properties}"

        return graph, f"Error: Unknown target '{target}'."
  
    def _clear(self, parts: list, graph: Graph) -> tuple[Graph, str]:

        if len(parts) < 2:
            return graph, "Error: Expected 'clear graph' or 'clear console'"

        target = parts[1].lower()

        if target == "console":
            return graph, "__CLEAR_CONSOLE__"

        if target == "graph":
            new_graph = Graph(directed=graph.directed)
            return new_graph, "Graph cleared."

        return graph, f"Error: Unknown target '{target}'."
  
    def _help(self) -> str:
        return (
            "Available commands:\n"
            "  create node --id=<id> --property <key>=<value> ...\n"
            "  create edge --from=<id> --to=<id> [--weight=<w>]\n"
            "  edit node --id=<id> --property <key>=<value> ...\n"
            "  edit edge --from=<id> --to=<id> --weight=<w>\n"
            "  delete node --id=<id>\n"
            "  delete edge --from=<id> --to=<id>\n"
            "  search <query>\n"
            "  filter <attribute> <operator> <value>\n"
            "  show nodes\n"
            "  show edges\n"
            "  show node <id>\n"
            "  clear graph\n"
            "  clear console\n"
            "  help"
        )

   
    def _parse_id_and_properties(self, parts: list) -> tuple:
        node_id = None
        properties = {}
        i = 0
        while i < len(parts):
            part = parts[i]
            if part.startswith("--id="):
                node_id = part[5:]
            elif part == "--property" and i + 1 < len(parts):
                i += 1
                kv = parts[i]
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    properties[k] = self._auto_cast(v)
            i += 1
        return node_id, properties

    def _parse_param(self, parts: list, param: str) -> str | None:
        for part in parts:
            if part.startswith(f"{param}="):
                return part[len(param) + 1:]
        return None

    def _auto_cast(self, value: str):
        try:
            return int(value)
        except ValueError:
            pass
        try:
            return float(value)
        except ValueError:
            pass
        if value.lower() in ['true', 'yes']:
            return True
        if value.lower() in ['false', 'no']:
            return False
        return value