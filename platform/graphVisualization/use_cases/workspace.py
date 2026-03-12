from .graph_manager import GraphManager

class Workspace:

    def __init__(self, id):
        self.id = id

        self.graph_manager = GraphManager()
        self.graph = None
        self.datasource = None
        self.visualizer = None

        self.search_query = None
        self.filters = []
        self.selected_plugin = None
        self.filename = None

    def set_graph(self, graph):
        self.graph_manager.set_original_graph(graph)
        self.refresh_graph()

    def refresh_graph(self):
        self.graph = self.graph_manager.get_current_graph()

    def set_datasource(self, datasource):
        self.datasource = datasource

    def set_visualizer(self, visualizer):
        self.visualizer = visualizer

    def set_search(self, query):
        self.search_query = query
        self.graph_manager.clear_search()
        if query:
            self.graph_manager.add_search(query)
        self.refresh_graph()

    def add_filter(self, filter_rule):
        self.filters.append(filter_rule)
        self.graph_manager.add_filter(filter_rule)
        self.refresh_graph()

    def clear_filters(self):
        self.filters = []
        self.graph_manager.clear_filters()
        self.refresh_graph()

    def set_selected_plugin(self, plugin_id): 
        self.selected_plugin = plugin_id

    def set_filename(self, filename):
        self.filename = filename