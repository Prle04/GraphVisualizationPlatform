from importlib.metadata import entry_points


eps = entry_points()

print("ALL ENTRY POINTS:\n")

for group in eps:
    print(group)