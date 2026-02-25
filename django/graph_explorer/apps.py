from django.apps import AppConfig


class GraphExplorerConfig(AppConfig):
    name = 'graph_explorer'

    def ready(self):
        # On application start load all plugins
        #self.plugin_service.load_plugins(datasource_group)
        pass