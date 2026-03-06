from __future__ import annotations
from datetime import datetime

class Node:
    def __init__(self, identifier: str, data: dict = None):
        self.id = identifier
        self.data = data if data is not None else {}

    def __str__(self):
        ret = ""
        for key in self.data:
            ret += str(key) + ": " + str(self.data[key]) + "\n"
        return ret
    
class Graph:
    def __init__(self, directed: bool = True):
        self.directed = directed
        self.nodes = {}
        self.outgoing = {}
        self.incoming = {}

    def edge_count(self):
        return sum(len(v) for v in self.outgoing.values())

    def add_node(self, node: Node):
        self.nodes[node.id] = node
        self.outgoing[node.id] = {}
        self.incoming[node.id] = {}

    def add_edge(self, from_id: str, to_id: str, weight: float = 1.0):
        if from_id not in self.nodes or to_id not in self.nodes:
            raise ValueError("Both nodes must exist before adding an edge")
        
        self.outgoing[from_id][to_id] = weight
        self.incoming[to_id][from_id] = weight

        if not self.directed:
            # Add the reverse direction automatically
            self.outgoing[to_id][from_id] = weight
            self.incoming[from_id][to_id] = weight

    def remove_edge(self, from_id: str, to_id: str):
        if from_id not in self.nodes or to_id not in self.nodes:
            raise ValueError("Both nodes must exist before removing an edge")
        
        if to_id not in self.outgoing[from_id]:
            raise ValueError("Edge does not exist")
        self.outgoing[from_id].pop(to_id, None)
        self.incoming[to_id].pop(from_id, None)

        if not self.directed:
            self.outgoing[to_id].pop(from_id, None)
            self.incoming[from_id].pop(to_id, None)

    def remove_node(self, node_id: str):
        if node_id not in self.nodes:
            raise ValueError("Node does not exist")
        self.nodes.pop(node_id, None)
        self.outgoing.pop(node_id, None)
        self.incoming.pop(node_id, None)
        for nid in self.nodes:
            self.outgoing[nid].pop(node_id, None)
            self.incoming[nid].pop(node_id, None)

    def search(self, query: str) -> Graph:
        g=Graph(directed=self.directed)
        for node_id, node in self.nodes.items():
            if self.check_query(node.data, query):
                g.add_node(node)

        for node_id in g.nodes:
            for to_id, weight in self.outgoing[node_id].items():
                if to_id in g.nodes:
                    g.add_edge(node_id, to_id, weight)

        return g

    def check_query(self, data: dict, query: str) -> bool:
        for key in data:
            if query.lower() in str(data[key]).lower():
                return True
        return False
    
    def filter(self, query: str) -> Graph:
        
        tokens = query.strip().split(" ")
        if len(tokens)<3 or len(tokens)>4:
            raise ValueError("Invalid query format. Expected format: 'attribute operator value'")
    
        attribute=tokens[0]
        operator=tokens[1]
        value = tokens[2]

        
        if not self.nodes:
            return Graph(directed=self.directed)
        
        first_node = next(iter(self.nodes.values()))
        if attribute not in first_node.data:
            raise ValueError(f"Attribute '{attribute}' does not exist in node data")
        
        type_of_attribute = type(first_node.data[attribute])
        value = self.convert_value(value, type_of_attribute,tokens)

        g= Graph(directed=self.directed)

        for node_id, node in self.nodes.items():
            if self.filter_operator_check(node, attribute, operator, value):
                g.add_node(node)

        for node_id in g.nodes:
            for to_id, weight in self.outgoing[node_id].items():
                if to_id in g.nodes:
                    g.add_edge(node_id, to_id, weight)

        return g
    
    def filter_operator_check(self, node: Node, attribute: str, operator: str, value):
        node_value = node.data.get(attribute)
        if node_value is None:
            return False
        
        if operator == "==":
            return node_value == value
        elif operator == "!=":
            return node_value != value
        elif operator == "<":
            return node_value < value
        elif operator == "<=":
            return node_value <= value
        elif operator == ">":
            return node_value > value
        elif operator == ">=":
            return node_value >= value
        else:
            raise ValueError(f"Unsupported operator '{operator}'")
    
    def convert_value(self, value: str, type_of_attribute, tokens):
        if type_of_attribute == bool:
            if value.lower() in ['true', '1', 'yes']:
                return True
            elif value.lower() in ['false', '0', 'no']:
                return False
            else:
                raise ValueError(f"Value '{value}' cannot be converted to bool")
            
        elif type_of_attribute == int:
            try:
                return int(value)
            except ValueError:
                raise ValueError(f"Value '{value}' cannot be converted to int")

        elif type_of_attribute == float:
            try:
                return float(value)
            except ValueError:
                raise ValueError(f"Value '{value}' cannot be converted to float")
            
            
        elif type_of_attribute == datetime:
            if len(tokens) == 4:
                # query like: "created_at >= 2024-01-15 10:30:00"
                value = value + " " + tokens[3]
            try:
                return datetime.strptime(value, "%Y-%m-%d %H:%M:%S") if len(tokens) == 4 else datetime.fromisoformat(value)
            except ValueError:
                raise ValueError(f"Value '{value}' cannot be converted to datetime. Expected format: 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM:SS'")

        return value


