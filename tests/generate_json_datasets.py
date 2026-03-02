import json
import random
import os

OUTPUT = "json_tests"

os.makedirs(OUTPUT, exist_ok=True)


def basic_graph():

    data = {
        "edges": [
            {"source": "A", "target": "B"},
            {"source": "B", "target": "C"}
        ]
    }

    with open(f"{OUTPUT}/basic_graph.json", "w") as f:
        json.dump(data, f)



def large_graph(n=100000):

    edges = []

    for i in range(n):
        edges.append({
            "source": f"N{i}",
            "target": f"N{i+1}"
        })

    with open(f"{OUTPUT}/large_graph.json", "w") as f:
        json.dump({"edges": edges}, f)



def deep_graph():

    data = {
        "response": {
            "payload": {
                "network": {
                    "graph": {
                        "edges": [
                            {"source": "X", "target": "Y"}
                        ]
                    }
                }
            }
        }
    }

    with open(f"{OUTPUT}/deep_graph.json", "w") as f:
        json.dump(data, f)



def huge_array():

    data = {
        "items": [{"value": i} for i in range(50000)]
    }

    with open(f"{OUTPUT}/huge_array.json", "w") as f:
        json.dump(data, f)



def numeric_ids():

    edges = []

    for i in range(20000):
        edges.append({
            "from": i,
            "to": i + 1
        })

    with open(f"{OUTPUT}/numeric_ids.json", "w") as f:
        json.dump({"links": edges}, f)



def random_graph():

    edges = []

    for _ in range(50000):

        edges.append({
            "source": random.randint(1, 5000),
            "target": random.randint(1, 5000),
            "weight": random.random()
        })

    with open(f"{OUTPUT}/random_graph.json", "w") as f:
        json.dump({"edges": edges}, f)



def structure_json():

    data = {
        "company": {
            "departments": [
                {
                    "employees": [
                        {"name": "Luka"},
                        {"name": "Ana"}
                    ]
                }
            ]
        }
    }

    with open(f"{OUTPUT}/structure.json", "w") as f:
        json.dump(data, f)



print("Generating datasets...")

basic_graph()
large_graph()
deep_graph()
huge_array()
numeric_ids()
random_graph()
structure_json()

print("DONE -> folder json_tests/")