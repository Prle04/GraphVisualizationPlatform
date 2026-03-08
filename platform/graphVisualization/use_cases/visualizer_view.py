from graphVisualization.api.model import Graph, Node
from graphVisualization.api.services.plugin import VisualizationPlugin

from .const import VISUALIZER_GROUP, DATASOURCE_GROUP
from .plugin_recognition import PluginService

from importlib.metadata import entry_points

class VisualizerView(object):

    def __init__(self, plugin_service: PluginService):
        self.__plugin_service = plugin_service

    def render(self, plugin_id: str, graph) -> str:
        graph_html = ""

        plugins = self.__plugin_service.plugins[VISUALIZER_GROUP]

        for p in plugins:
            if p.identifier() == plugin_id:
                graph_html = p.visualize(graph)
                break

        return graph_html
    
    def generate_graph(self):
        return self.__generate_test_graph()
    
    def get_datasource_plugin(self, plugin_name: str = "json"): # plugin_name: str ="datasource_wikipedia"
        for ep in entry_points(group="graphVisualization.datasource"):
            if ep.name == plugin_name:
                return ep.load()
        raise RuntimeError(f"Plugin '{plugin_name}' not found in entry point group 'graph.datasource'")

    def __generate_test_graph(self):
        plugin_cls = self.get_datasource_plugin()
        plugin = plugin_cls()

        start_page = "Vojvodina"  # You can change this to any Wikipedia page title you want to start from
        depth = 2
        max_links_per_page = 20

        # datasource json
        graph = plugin.load(file_path="D:/GitHub/GraphVisualizationPlatform/tests/json_tests/big_attributes_graph.json")

        # datasource wikipedia
        # graph = plugin.load(start=start_page, depth=depth, max_links_per_page=max_links_per_page)

        return graph
