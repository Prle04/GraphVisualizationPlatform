from django.shortcuts import render, redirect
from django.apps import apps
from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.simple_visualizer_view import SimpleVisualizerView

from .apps import visualizer_group


def index(request):
    plugin_service: PluginService = apps.get_app_config('graph_explorer').plugin_service
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    return render(request, 'index.html', {'title': 'Index', 'visualizer_plugins': visualizer_plugins})

def visualizer_plugin(request, id):
    request.session['selected_visualizer_plugin'] = id
    selected_plugin = request.session['selected_visualizer_plugin']
    plugin_service: PluginService = apps.get_app_config('graph_explorer').plugin_service
    visualizer_plugins = plugin_service.plugins[visualizer_group]

    simple_view = SimpleVisualizerView(plugin_service)
    return render(request, 'index.html', {'title': 'Index', 'visualizer_plugins': visualizer_plugins, 'graph_html': simple_view.render(selected_plugin)})