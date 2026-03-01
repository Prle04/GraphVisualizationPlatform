import sys
import os
import time

# da Python vidi datasource plugin
sys.path.append(
    os.path.abspath("../datasource-json")
)

from graphVisualization.json.datasource import JSONDataSource


DATASETS = [
    "json_tests/basic_graph.json",
    "json_tests/deep_graph.json",
    "json_tests/large_graph.json",
    "json_tests/structure.json",
    "json_tests/numeric_ids.json",
    "json_tests/random_graph.json",
    "json_tests/huge_array.json",
    "json_tests/final_boss.json"
]


def run():

    ds = JSONDataSource()

    for dataset in DATASETS:

        print("\n==============================")
        print("Testing:", dataset)

        start = time.time()

        try:

            graph = ds.load(
                file_path=dataset
            )

            elapsed = time.time() - start

            print("SUCCESS")
            print("Nodes:", len(graph.nodes))
            print("Time:", round(elapsed, 2), "sec")

        except Exception as e:

            print("FAILED ❌")
            print(e)


if __name__ == "__main__":
    run()