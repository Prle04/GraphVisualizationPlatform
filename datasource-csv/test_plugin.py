from graphVisualization.csv.datasource import CSVDataSource


plugin = CSVDataSource()

graph = plugin.load(
    file_path="test.csv",
    source_column="source",
    target_column="target"
)

print("Nodes:")
for node_id in graph.nodes:
    print(node_id)

print("\nEdges:")
for src, targets in graph.outgoing.items():
    for dst in targets:
        print(src, "->", dst)