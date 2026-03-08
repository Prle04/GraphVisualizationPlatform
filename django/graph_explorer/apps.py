from django.apps import AppConfig

visualizer_group = 'graphVisualization.visualizer'

class GraphExplorerConfig(AppConfig):
    name = 'graph_explorer'

    def ready(self):
        from . import singletons
        singletons.get_plugin_service().load_plugins(visualizer_group)
        if not singletons.get_workspace_manager().get_active_workspace():
            singletons.get_workspace_manager().create_workspace()