from django.shortcuts import render, redirect
from django.apps import apps
from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.visualizer_view import VisualizerView
from .apps import visualizer_group

def index(request):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service = app_config.plugin_service
    workspace_manager = app_config.workspace_manager
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()
    graph_html = ""
    if active_workspace and active_workspace.graph and active_workspace.visualizer:
        view = VisualizerView(plugin_service)
        graph_html = view.render(active_workspace.visualizer, active_workspace.graph)
    return render(request, 'index.html', {
        'title': 'Index',
        'visualizer_plugins': visualizer_plugins,
        'graph_html': graph_html,
        'workspaces': workspaces,
        'active_workspace': active_workspace
    })

def visualizer_plugin(request, id):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service = app_config.plugin_service
    workspace_manager = app_config.workspace_manager
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    view = VisualizerView(plugin_service)
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()
    if not active_workspace:
        return redirect('index')
    if active_workspace.graph:
        graph = active_workspace.graph
    else:
        graph = view.generate_graph()
        active_workspace.set_graph(graph)
    active_workspace.set_visualizer(id)
    graph_html = view.render(id, graph)
    bird_html = view.render(id, graph, svg_id="bird-svg")
    script = view.get_platform_scripts()
    return render(request, 'index.html', {
        'title': 'Index',
        'visualizer_plugins': visualizer_plugins,
        'graph_html': graph_html,
        'bird_html': bird_html,
        'platform_scripts': script,
        'workspaces': workspaces,
        'active_workspace': active_workspace
    })

def create_workspace(request):
    apps.get_app_config('graph_explorer').workspace_manager.create_workspace()
    return redirect('index')

def set_workspace(request, id):
    apps.get_app_config('graph_explorer').workspace_manager.set_active_workspace(id)
    return redirect('index')

def delete_workspace(request, id):
    workspace_manager = apps.get_app_config('graph_explorer').workspace_manager
    if id in workspace_manager.workspaces:
        del workspace_manager.workspaces[id]
        if workspace_manager.active_workspace_id == id:
            remaining = list(workspace_manager.workspaces.keys())
            workspace_manager.active_workspace_id = remaining[-1] if remaining else None
    return redirect('index')