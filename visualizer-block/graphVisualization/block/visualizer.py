import os
from datetime import datetime, date

from jinja2 import Environment, FileSystemLoader

from graphVisualization.api.services.plugin import VisualizationPlugin
from graphVisualization.api.model import Graph


def serialize_node_data(data: dict) -> dict:
    return {
        k: v.isoformat() if isinstance(v, (datetime, date)) else v
        for k, v in data.items()
    }


class BlockVisualizer(VisualizationPlugin):

    def identifier(self) -> str:
        return "visualizer_block"

    def name(self) -> str:
        return "Block visualizer"

    def visualize(self, graph: Graph, svg_id: str = "d3-svg") -> str:
        nodes = [
            {"id": nid, **serialize_node_data(node.data)}
            for nid, node in graph.nodes.items()
        ]

        links = [
            {"source": from_id, "target": to_id, "weight": weight}
            for from_id, targets in graph.outgoing.items()
            for to_id, weight in targets.items()
        ]

        template_dir = os.path.join(os.path.dirname(__file__), "templates")
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template("graph.html.jinja2")

        return template.render(
            nodes=nodes,
            links=links,
            directed=graph.directed,
            svg_id=svg_id,
        )