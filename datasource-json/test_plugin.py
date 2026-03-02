from graphVisualization.json.datasource import JSONDataSource

plugin = JSONDataSource()

graph = plugin.load(
    file_path="test.json"
)

print("Nodes:")
for node_id in graph.nodes:
    print(node_id)

print("\nEdges:")
for src, targets in graph.outgoing.items():
    for dst in targets:
        print(src, "->", dst)