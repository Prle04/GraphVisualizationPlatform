from django.apps import AppConfig

visualizer_group = 'graphVisualization.visualizer'

class GraphExplorerConfig(AppConfig):
    name = 'graph_explorer'

    def ready(self):
        from . import singletons  # import ovdje, ne na vrhu!
        singletons.plugin_service.load_plugins(visualizer_group)
        if not singletons.workspace_manager.get_active_workspace():
            singletons.workspace_manager.create_workspace()