from django.shortcuts import render, redirect
from django.apps import apps

from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.visualizer_view import VisualizerView

from .apps import visualizer_group


def index(request):

    app_config = apps.get_app_config('graph_explorer')

    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager

    visualizer_plugins = plugin_service.plugins[visualizer_group]

    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()

    graph_html = ""
    if active_workspace and active_workspace.graph:
        graph_html = active_workspace.graph

    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'graph_html': graph_html,
            'workspaces': workspaces,
            'active_workspace': active_workspace
        }
    )


def visualizer_plugin(request, id):

    request.session['selected_visualizer_plugin'] = id
    selected_plugin = request.session['selected_visualizer_plugin']

    app_config = apps.get_app_config('graph_explorer')

    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager

    visualizer_plugins = plugin_service.plugins[visualizer_group]

    view = VisualizerView(plugin_service)

    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()

    # Ako workspace već ima graf → koristi ga
    if active_workspace and active_workspace.graph:
        graph_html = active_workspace.graph
    else:
        graph_html = view.render(selected_plugin)

        if active_workspace:
            active_workspace.set_graph(graph_html)

    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'graph_html': graph_html,
            'workspaces': workspaces,
            'active_workspace': active_workspace
        }
    )


def create_workspace(request):

    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager

    workspace_manager.create_workspace()

    return redirect('index')


def set_workspace(request, id):

    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager

    workspace_manager.set_active_workspace(id)

    return redirect('index')


def delete_workspace(request, id):

    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager

    if id in workspace_manager.workspaces:
        del workspace_manager.workspaces[id]

    return redirect('index')