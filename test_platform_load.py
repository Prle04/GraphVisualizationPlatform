from graphVisualization.use_cases.plugin_recognition import PluginService

service = PluginService()

service.load_plugins("graphVisualization.datasource")

print("\nLoaded plugins:\n")

for plugin in service.plugins["graphVisualization.datasource"]:
    print(plugin.name(), "-", plugin.identifier())