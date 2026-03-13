from graphVisualization.api.model.graphClass import Graph
import shlex

class CLIParser:

    def execute(self, command: str, manager) -> tuple[Graph | None, str]:
        """
        Izvrsava komandu nad grafom.
        Vraca (graph, output_message)
        """
        if manager is None:
            return None, "Error: No graph loaded."

        graph = manager.get_current_graph()
        if graph is None:
            return None, "Error: No graph loaded."

        #parts = command.strip().split()
        parts = shlex.split(command.strip())
        if not parts:
            return graph, ""

        cmd = parts[0].lower()

        try:
            if cmd == "create":
                return self._create(parts, manager)
            elif cmd == "edit":
                return self._edit(parts, manager)
            elif cmd == "delete":
                return self._delete(parts, manager)
            elif cmd == "search":
                return self._search(parts, manager)
            elif cmd == "filter":
                return self._filter(parts, manager)
            elif cmd == "show":
                return self._show(parts, graph)
            elif cmd == "clear":
                return self._clear(parts, manager)
            elif cmd == "help":
                return graph, self._help()
            else:
                return graph, f"Error: Unknown command '{cmd}'. Type 'help' for available commands."
        except Exception as e:
            return manager.get_current_graph(), f"Error: {str(e)}"

   
    def _create(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'create node' or 'create edge'"

        target = parts[1].lower()

        if target == "node":
            return self._create_node(parts, manager)
        elif target == "edge":
            return self._create_edge(parts, manager)
        else:
            return manager.get_current_graph(), f"Error: Unknown target '{target}'. Use 'node' or 'edge'."

    def _create_node(self, parts: list, manager) -> tuple[Graph, str]:
        node_id, properties = self._parse_id_and_properties(parts[2:])
        if node_id is None:
            return manager.get_current_graph(), "Error: Missing --id parameter."
        manager.add_node(node_id, properties)
        return manager.get_current_graph(), f"Node '{node_id}' created with properties: {properties}"

    def _create_edge(self, parts: list, manager) -> tuple[Graph, str]:
        from_id = self._parse_param(parts[2:], "--from")
        to_id = self._parse_param(parts[2:], "--to")
        weight = float(self._parse_param(parts[2:], "--weight") or 1.0)

        if from_id is None or to_id is None:
            return manager.get_current_graph(), "Error: Missing --from or --to parameter."
        manager.add_edge(from_id, to_id, weight)
        return manager.get_current_graph(), f"Edge from '{from_id}' to '{to_id}' created."

  
    def _edit(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'edit node' or 'edit edge'"

        target = parts[1].lower()

        if target == "node":
            node_id, properties = self._parse_id_and_properties(parts[2:])
            if node_id is None:
                return manager.get_current_graph(), "Error: Missing --id parameter."
            manager.edit_node(node_id, properties)
            return manager.get_current_graph(), f"Node '{node_id}' updated with: {properties}"

        elif target == "edge":
            from_id = self._parse_param(parts[2:], "--from")
            to_id = self._parse_param(parts[2:], "--to")
            weight = self._parse_param(parts[2:], "--weight")

            if from_id is None or to_id is None:
                return manager.get_current_graph(), "Error: Missing --from or --to parameter."

            if weight is not None:
                manager.edit_edge(from_id, to_id, float(weight))
                return manager.get_current_graph(), f"Edge from '{from_id}' to '{to_id}' weight updated to {weight}."

            return manager.get_current_graph(), "Error: Nothing to update. Use --weight."

        return manager.get_current_graph(), f"Error: Unknown target '{target}'."

    def _delete(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'delete node' or 'delete edge'"

        target = parts[1].lower()

        if target == "node":
            node_id, _ = self._parse_id_and_properties(parts[2:])
            if node_id is None:
                return manager.get_current_graph(), "Error: Missing --id parameter."
            manager.delete_node(node_id)
            return manager.get_current_graph(), f"Node '{node_id}' deleted."

        elif target == "edge":
            from_id = self._parse_param(parts[2:], "--from")
            to_id = self._parse_param(parts[2:], "--to")

            if from_id is None or to_id is None:
                return manager.get_current_graph(), "Error: Missing --from or --to parameter."

            manager.delete_edge(from_id, to_id)
            return manager.get_current_graph(), f"Edge from '{from_id}' to '{to_id}' deleted."

        return manager.get_current_graph(), f"Error: Unknown target '{target}'."

    def _search(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'search <query>'"
        query = " ".join(parts[1:]).strip("'\"")
        manager.add_search(query)
        result = manager.get_current_graph()
        if not result.nodes:
            return result, f"Search '{query}' added. No nodes match all active search/filter chips."
            
        node_ids = list(result.nodes.keys())
        return result, f"Search '{query}' added. Found {len(node_ids)} node(s): {', '.join(node_ids)}"

    def _filter(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'filter <attribute> <operator> <value>'"
        query = " ".join(parts[1:]).strip("'\"")
        manager.add_filter(query)
        result = manager.get_current_graph()
        if not result.nodes:
            return result, f"No nodes match filter '{query}'."
        node_ids = list(result.nodes.keys())
        return result, f"Filter matched {len(node_ids)} node(s): {', '.join(node_ids)}"
    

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
  
    def _clear(self, parts: list, manager) -> tuple[Graph, str]:
        if len(parts) < 2:
            return manager.get_current_graph(), "Error: Expected 'clear graph', 'clear console', 'clear search' or 'clear filters'"

        target = parts[1].lower()

        if target == "console":
            return manager.get_current_graph(), "__CLEAR_CONSOLE__"

        if target == "graph":
            manager.clear_graph()
            return manager.get_current_graph(), "Graph cleared."

        if target == "search":
            manager.clear_search()
            return manager.get_current_graph(), "Search cleared."

        if target == "filters":
            manager.clear_filters()
            return manager.get_current_graph(), "Filters cleared."

        return manager.get_current_graph(), f"Error: Unknown target '{target}'."
  
    def _help(self) -> str:
        return (
            "Available commands:\n"
            "  create node --id=<id> --property <key>=<value> ...\n"
            "  create edge --from=<id> --to=<id> [--weight=<w>]\n"
            "  edit node --id=<id> --property <key>=<value> ...\n"
            "  edit edge --from=<id> --to=<id> --weight=<w>\n"
            "  delete node --id=<id>\n"
            "  delete edge --from=<id> --to=<id>\n"
            "  search <query> (adds a search chip)\n"
            "  filter <attribute> <operator> <value> (operators: == != < <= > >=)\n"
            "  show nodes\n"
            "  show edges\n"
            "  show node <id>\n"
            "  clear graph\n"
            "  clear search (clears all search chips)\n"
            "  clear filters\n"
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