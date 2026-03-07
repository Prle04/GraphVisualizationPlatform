class Workspace:

    def __init__(self, id):
        self.id = id

        self.graph = None
        self.datasource = None
        self.visualizer = None

        self.search_query = None
        self.filters = []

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