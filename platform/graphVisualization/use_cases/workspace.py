class Workspace:

    def __init__(self, id):
        self.id = id

        self.graph = None
        self.datasource = None
        self.visualizer = None

        self.search_query = None
        self.filters = []
        self.selected_plugin = None
        self.filename = None

    def set_graph(self, graph):
        self.graph = graph

    def set_datasource(self, datasource):
        self.datasource = datasource

    def set_visualizer(self, visualizer):
        self.visualizer = visualizer

    def set_search(self, query):
        self.search_query = query

    def add_filter(self, filter_rule):
        self.filters.append(filter_rule)

    def clear_filters(self):
        self.filters = []

    def set_selected_plugin(self, plugin_id): 
        self.selected_plugin = plugin_id

    def set_filename(self, filename):
        self.filename = filename