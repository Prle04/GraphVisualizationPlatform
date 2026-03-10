from graphVisualization.api.model import Graph, Node
from graphVisualization.api.services.plugin import VisualizationPlugin
from django.templatetags.static import static

from .const import VISUALIZER_GROUP, DATASOURCE_GROUP
from .plugin_recognition import PluginService

from importlib.metadata import entry_points

class VisualizerView(object):

    def __init__(self, plugin_service: PluginService):
        self.__plugin_service = plugin_service

    def render(self, plugin_id: str, graph, svg_id: str = "d3-svg") -> str:
        graph_html = ""

        plugins = self.__plugin_service.plugins[VISUALIZER_GROUP]

        for p in plugins:
            if p.identifier() == plugin_id:
                graph_html = p.visualize(graph, svg_id)
                break

        return graph_html
    
    def generate_graph(self):
        return self.__generate_test_graph()

    def get_platform_scripts(self) -> str:
        observer_url = static('observer.js')
        platform_url = static('main.js')
        tooltip_html = '''
        <div id="platform-tooltip" style="
            position:absolute; background:#1a1a2e; color:#e0e0e0;
            border:1px solid #4f8ef7; padding:6px 10px; border-radius:4px;
            font-size:12px; font-family:monospace; pointer-events:none;
            opacity:0; transition:opacity 0.15s; z-index:1000;">
        </div>
        '''
        return f'''
            {tooltip_html}
            <script src="{observer_url}"></script>
            <script src="{platform_url}"></script>
        '''
    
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
        graph = plugin.load(file_path="D:/GitHub/GraphVisualizationPlatform/tests/json_tests/cyclic_graph_200.json")

        # datasource wikipedia
        # graph = plugin.load(start=start_page, depth=depth, max_links_per_page=max_links_per_page)

        return graph
