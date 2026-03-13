from django.shortcuts import render, redirect
from django.apps import apps
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from importlib.metadata import entry_points

from django.contrib import messages
from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.visualizer_view import VisualizerView
from graphVisualization.use_cases.cli_parser import CLIParser

from .apps import visualizer_group
from graphVisualization.use_cases.tree_view import build_tree_payload



def _build_graph_context(plugin_service, active_workspace):
    graph_html = ""
    bird_html = ""
    script = ""
    if active_workspace and active_workspace.graph and active_workspace.selected_plugin:
        view = VisualizerView(plugin_service)
        graph_html = view.render(active_workspace.selected_plugin, active_workspace)
        bird_html = view.render(active_workspace.selected_plugin, active_workspace, svg_id="bird-svg")
        script = view.get_platform_scripts()
    return graph_html, bird_html, script


def _active_filters_for_workspace(workspace):
    if not workspace:
        return []
    return workspace.graph_manager.get_filters()


def _active_searches_for_workspace(workspace):
    if not workspace:
        return []
    return workspace.graph_manager.get_searches()


def _node_count_for_workspace(workspace):
    if not workspace or not workspace.graph:
        return 0
    return len(workspace.graph.nodes)

def index(request):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager
    plugin_service.load_plugins(visualizer_group)
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()

    tree_view_data = None
    nodes_dict = {}

    if active_workspace and active_workspace.graph:
        tree_view_data, nodes_dict = build_tree_payload(active_workspace.graph)

    graph_html, bird_html, script = _build_graph_context(plugin_service, active_workspace)
    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'workspaces': workspaces,
            'active_workspace': active_workspace,
            'datasources': get_available_datasources(),
            'tree_view_data': tree_view_data,
            'nodes_dict': nodes_dict,
            'graph_html': graph_html,
            'bird_html': bird_html,
            'platform_scripts': script,
            'active_filters': _active_filters_for_workspace(active_workspace),
            'active_searches': _active_searches_for_workspace(active_workspace),
            'node_count': _node_count_for_workspace(active_workspace),
        }
    )


def visualizer_plugin(request, id):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager

    plugin_service.load_plugins(visualizer_group)
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    view = VisualizerView(plugin_service)
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()

    if active_workspace:
        active_workspace.set_selected_plugin(id)

    graph_html = view.render(id, active_workspace)
    bird_html = view.render(id, active_workspace, svg_id="bird-svg")
    script = view.get_platform_scripts()

    tree_view_data = None
    nodes_dict = {}

    if active_workspace and active_workspace.graph:
        tree_view_data, nodes_dict = build_tree_payload(active_workspace.graph)

    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'graph_html': graph_html,
            'bird_html': bird_html,
            'platform_scripts': script,
            'workspaces': workspaces,
            'active_workspace': active_workspace,
            'datasources': get_available_datasources(),
            'tree_view_data': tree_view_data,
            'nodes_dict': nodes_dict,
            'active_filters': _active_filters_for_workspace(active_workspace),
            'active_searches': _active_searches_for_workspace(active_workspace),
            'node_count': _node_count_for_workspace(active_workspace),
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
    plugin_service = app_config.plugin_service
    workspace_manager.set_active_workspace(id)

    workspace = workspace_manager.get_active_workspace()

    tree_view_data = None
    nodes_dict = {}

    if workspace and workspace.graph:
        tree_view_data, nodes_dict = build_tree_payload(workspace.graph)

    if workspace and workspace.graph and workspace.selected_plugin:
        view = VisualizerView(plugin_service)
        graph_html = view.render(workspace.selected_plugin, workspace)
        bird_html = view.render(workspace.selected_plugin, workspace, svg_id="bird-svg")
        script = view.get_platform_scripts()
        plugin_service.load_plugins(visualizer_group)
        visualizer_plugins = plugin_service.plugins[visualizer_group]

        

        return render(
            request,
            'index.html',
            {
                'title': 'Index',
                'visualizer_plugins': visualizer_plugins,
                'graph_html': graph_html,
                'bird_html': bird_html,
                'platform_scripts': script,
                'workspaces': workspace_manager.get_all_workspaces(),
                'active_workspace': workspace,
                'datasources': get_available_datasources(),
                'tree_view_data': tree_view_data,
                'nodes_dict': nodes_dict,
                'active_filters': _active_filters_for_workspace(workspace),
                'active_searches': _active_searches_for_workspace(workspace),
                'node_count': _node_count_for_workspace(workspace),
            }
        )

    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': plugin_service.plugins[visualizer_group],
            'workspaces': workspace_manager.get_all_workspaces(),
            'active_workspace': workspace,
            'datasources': get_available_datasources(),
            'tree_view_data': tree_view_data,
            'nodes_dict': nodes_dict,
        }
    )


def delete_workspace(request, id):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    if id in workspace_manager.workspaces:
        del workspace_manager.workspaces[id]
    return redirect('index')


@require_POST
def open_file(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    plugin_service = app_config.plugin_service
    workspace = workspace_manager.get_active_workspace()
    json_file = request.FILES.get('json_file')

    if json_file and workspace:
        try:
            import tempfile
            import os

            workspace.set_filename(json_file.name)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as tmp:
                for chunk in json_file.chunks():
                    tmp.write(chunk)
                tmp_path = tmp.name

            view = VisualizerView(plugin_service)
            view.load_json(tmp_path, workspace)
            os.unlink(tmp_path)
        except Exception as e:
            print(f"Error loading file: {e}")

    return redirect('index')


@require_POST
def search_wikipedia(request):

    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    plugin_service = app_config.plugin_service

    workspace = workspace_manager.get_active_workspace()

    query = request.POST.get('query', '').strip()
    depth = int(request.POST.get('depth', 2))
    max_links = int(request.POST.get('max_links', 20))

    if query and workspace:
        workspace.set_search(query)

        try:
            view = VisualizerView(plugin_service)
            view.load_wikipedia(query, workspace, depth=depth, max_links=max_links)

        except Exception as e:
            print(f"Error loading wikipedia: {e}")

    return redirect('index')


@require_POST
def apply_search(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if not workspace:
        return redirect('index')

    query = request.POST.get('search_query', '').strip()
    try:
        workspace.graph_manager.add_search(query)
        workspace.refresh_graph()
    except Exception as e:
        messages.error(request, f"Search not added: {e}")

    return redirect('index')


@require_POST
def clear_search(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if workspace:
        workspace.graph_manager.clear_search()
        workspace.refresh_graph()

    return redirect('index')


@require_POST
def remove_search(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if workspace:
        search_id = request.POST.get('search_id', '').strip()
        if search_id:
            removed = workspace.graph_manager.remove_search(search_id)
            if not removed:
                messages.error(request, "Search chip not found.")
            workspace.refresh_graph()

    return redirect('index')


@require_POST
def add_filter(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if not workspace:
        return redirect('index')

    attribute = request.POST.get('filter_attribute', '').strip()
    operator = request.POST.get('filter_operator', '').strip()
    value = request.POST.get('filter_value', '').strip()

    if attribute and operator and value:
        query = f"{attribute} {operator} {value}"
        try:
            workspace.graph_manager.add_filter(query)
            workspace.refresh_graph()
        except Exception as e:
            messages.error(request, f"Filter not added: {e}")
    else:
        messages.error(request, "Filter requires attribute, operator and value.")

    return redirect('index')


@require_POST
def remove_filter(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if workspace:
        filter_id = request.POST.get('filter_id', '').strip()
        if filter_id:
            removed = workspace.graph_manager.remove_filter(filter_id)
            if not removed:
                messages.error(request, "Filter chip not found.")
            workspace.refresh_graph()

    return redirect('index')


@require_POST
def clear_filters(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if workspace:
        workspace.graph_manager.clear_filters()
        workspace.refresh_graph()

    return redirect('index')

def get_available_datasources():
    eps = entry_points(group="graphVisualization.datasource")
    return [ep.name for ep in eps]


@require_POST
def cli_command(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    command = request.POST.get('command', '').strip()

    if not command or not workspace:
        return JsonResponse({'output': 'Error: No command or workspace.'})

    parser = CLIParser()
    _, output = parser.execute(command, workspace.graph_manager)
    workspace.refresh_graph()

    if command.startswith("clear graph"):
        workspace.set_filename(None)
        workspace.set_search(None)

    if output == "__CLEAR_CONSOLE__":
        return JsonResponse({"clear_console": True})

    reload_needed = command.startswith(("create", "edit", "delete", "clear", "search", "filter"))

    response = {
        'output': output,
        'reload': reload_needed
    }

    return JsonResponse(response)

@require_POST
def clear_graph(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    workspace = workspace_manager.get_active_workspace()

    if workspace:
        workspace.graph_manager.clear_graph()
        workspace.refresh_graph()

        workspace.graph = None
        workspace.selected_plugin = None

        workspace.set_filename(None)
        workspace.set_search(None)

    return redirect('index')