from graphVisualization.api.model import Graph, Node
from graphVisualization.api.services.plugin import VisualizationPlugin

from .const import VISUALIZER_GROUP
from .plugin_recognition import PluginService

class SimpleVisualizerView(object):

    def __init__(self, plugin_service: PluginService):
        self.__plugin_service = plugin_service

    def render(self, plugin_id: str, **kwargs) -> (str, str):
        graph_data  = self.__generate_test_graph()

        plugins = self.__plugin_service.plugins[VISUALIZER_GROUP]
        for p in plugins:
            if p.identifier() == plugin_id:
                graph_html = p.visualize(graph_data)

        return graph_html

    def __generate_test_graph(self):
        graph = Graph(directed=True)

        for i in range(1, 21):
            node = Node(
                identifier=f"N{i}",
                data={
                    "value": i * 10,
                    "active": i % 2 == 0,
                }
            )
            graph.add_node(node)

        edges = [
            ("N1", "N2"), ("N1", "N3"),
            ("N2", "N4"), ("N2", "N5"),
            ("N3", "N6"), ("N3", "N7"),
            ("N4", "N8"), ("N5", "N8"),
            ("N6", "N9"), ("N7", "N9"),
            ("N8", "N10"),
            ("N9", "N11"),
            ("N10", "N12"),
            ("N11", "N13"),
            ("N12", "N14"),
            ("N13", "N15"),
            ("N14", "N16"),
            ("N15", "N17"),
            ("N16", "N18"),
            ("N17", "N19"),
            ("N18", "N20"),
        ]

        for from_id, to_id in edges:
            graph.add_edge(from_id, to_id, weight=1.0)

        return graph
