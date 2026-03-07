from django.apps import AppConfig

from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.workspace_manager import WorkspaceManager

visualizer_group = 'graphVisualization.visualizer'


class GraphExplorerConfig(AppConfig):

    name = 'graph_explorer'

    plugin_service = PluginService()
    workspace_manager = WorkspaceManager()

    def ready(self):

        self.plugin_service.load_plugins(visualizer_group)

        # kreiraj prvi workspace ako ne postoji
        if not self.workspace_manager.get_active_workspace():
            self.workspace_manager.create_workspace()