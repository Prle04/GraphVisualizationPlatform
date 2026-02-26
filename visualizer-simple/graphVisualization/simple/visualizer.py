import os
from jinja2 import Environment, FileSystemLoader
from graphVisualization.api.services.plugin import VisualizationPlugin
from graphVisualization.api.model import Graph


class SimpleGraphVisualizer(VisualizationPlugin):

    def name(self) -> str:
        return "Graph simple visualizer"

    def identifier(self) -> str:
        return "visualizer_simple"

    def visualize(self, graph: Graph) -> str:
        nodes = [
            {"id": nid, **node.data}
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
        )