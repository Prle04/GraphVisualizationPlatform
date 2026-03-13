from graphVisualization.api.model import Graph, Node
from graphVisualization.api.services.plugin import VisualizationPlugin
from django.templatetags.static import static

from .const import VISUALIZER_GROUP, DATASOURCE_GROUP
from .plugin_recognition import PluginService
from .workspace import Workspace
from importlib.metadata import entry_points

class VisualizerView(object):
    def __init__(self, plugin_service: PluginService):
        self.__plugin_service = plugin_service

    def render(self, plugin_id: str, workspace: Workspace, svg_id: str = "d3-svg") -> str:
        graph_data = workspace.graph if workspace and workspace.graph else None
        
        if graph_data is None:
            return ""
        
        graph_html = ""
        plugins = self.__plugin_service.plugins[VISUALIZER_GROUP]
        for p in plugins:
            if p.identifier() == plugin_id:
                graph_html = p.visualize(graph_data, svg_id)
        return graph_html

    def load_json(self, file_path: str, workspace: Workspace) -> None:
        plugin_cls = self.get_datasource_plugin("json")
        plugin = plugin_cls()
        graph = plugin.load(file_path=file_path)
        workspace.set_graph(graph)
        workspace.set_datasource("json")

    def load_wikipedia(self, query: str, workspace: Workspace, depth: int = 2, max_links: int = 20) -> None:
        plugin_cls = self.get_datasource_plugin("datasource_wikipedia")
        plugin = plugin_cls()
        graph = plugin.load(start=query, depth=depth, max_links_per_page=max_links)
        workspace.set_graph(graph)
        workspace.set_datasource("wikipedia")

    def get_datasource_plugin(self, plugin_name: str = "json"):
        for ep in entry_points(group="graphVisualization.datasource"):
            if ep.name == plugin_name:
                return ep.load()
        raise RuntimeError(f"Plugin '{plugin_name}' not found in entry point group 'graph.datasource'")
        
    def get_platform_scripts(self) -> str:
        observer_url = static('observer.js')
        main_url = static('main.js')
        bird_url = static('bird_view.js')
        console_url = static('console.js')
        tree_url = static('tree_view.js')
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
            <script src="{main_url}"></script>
            <script src="{bird_url}"></script>
            <script src="{tree_url}"></script>
            <script src="{console_url}"></script>
        '''