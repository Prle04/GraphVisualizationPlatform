from django.shortcuts import render, redirect
from django.apps import apps
from django.views.decorators.http import require_POST
from graphVisualization.use_cases.plugin_recognition import PluginService
from graphVisualization.use_cases.visualizer_view import VisualizerView
from .apps import visualizer_group
from importlib.metadata import entry_points
from graphVisualization.use_cases.cli_parser import CLIParser
from django.http import JsonResponse

def index(request):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()
    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'workspaces': workspaces,
            'active_workspace': active_workspace,
            'datasources': get_available_datasources()
        }
    )


def visualizer_plugin(request, id):
    app_config = apps.get_app_config('graph_explorer')
    plugin_service: PluginService = app_config.plugin_service
    workspace_manager = app_config.workspace_manager
    visualizer_plugins = plugin_service.plugins[visualizer_group]
    view = VisualizerView(plugin_service)
    workspaces = workspace_manager.get_all_workspaces()
    active_workspace = workspace_manager.get_active_workspace()

    if active_workspace:
        active_workspace.set_selected_plugin(id)

    graph_html = view.render(id, active_workspace)
    # bird_html = view.render(id, active_workspace, svg_id="bird-svg")
    script = view.get_platform_scripts()

    return render(
        request,
        'index.html',
        {
            'title': 'Index',
            'visualizer_plugins': visualizer_plugins,
            'graph_html': graph_html,
            # 'bird_html': bird_html,
            'platform_scripts': script,
            'workspaces': workspaces,
            'active_workspace': active_workspace,
            'datasources': get_available_datasources()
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
    
    if workspace and workspace.graph and workspace.selected_plugin:
        view = VisualizerView(plugin_service)
        graph_html = view.render(workspace.selected_plugin, workspace)
        # bird_html = view.render(workspace.selected_plugin, workspace, svg_id="bird-svg")
        script = view.get_platform_scripts()
        visualizer_plugins = plugin_service.plugins[visualizer_group]
        return render(
            request,
            'index.html',
            {
                'title': 'Index',
                'visualizer_plugins': visualizer_plugins,
                'graph_html': graph_html,
                # 'bird_html': bird_html,
                'platform_scripts': script,
                'workspaces': workspace_manager.get_all_workspaces(),
                'active_workspace': workspace,
                'datasources': get_available_datasources()
            }
        )
    
    return redirect('index')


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
            import tempfile, os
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

def get_available_datasources():
    eps = entry_points(group="graphVisualization.datasource")
    return [ep.name for ep in eps]


@require_POST
def cli_command(request):
    app_config = apps.get_app_config('graph_explorer')
    workspace_manager = app_config.workspace_manager
    plugin_service = app_config.plugin_service
    workspace = workspace_manager.get_active_workspace()

    command = request.POST.get('command', '').strip()

    if not command or not workspace:
        return JsonResponse({'output': 'Error: No command or workspace.'})

    parser = CLIParser()
    new_graph, output = parser.execute(command, workspace.graph)
    workspace.set_graph(new_graph)

    if command.startswith("clear graph"):
        workspace.set_filename(None)
        workspace.set_search(None)


    if output == "__CLEAR_CONSOLE__":
        return JsonResponse({"clear_console": True})

    #graph_html = None  # None znaci ne diraj graph-area
    #if workspace.selected_plugin and workspace.graph:
    #    view = VisualizerView(plugin_service)
    #    graph_html = view.render(workspace.selected_plugin, workspace)


    

    reload_needed = command.startswith(("create", "edit", "delete", "clear graph"))

    response = {
        'output': output,
        'reload': reload_needed
    }

    return JsonResponse(response)