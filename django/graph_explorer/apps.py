from django.apps import AppConfig

from graphVisualization.use_cases.plugin_recognition import PluginService

visualizer_group = 'graphVisualization.visualizer'

class GraphExplorerConfig(AppConfig):
    name = 'graph_explorer'
    plugin_service = PluginService()

    def ready(self):
        self.plugin_service.load_plugins(visualizer_group)