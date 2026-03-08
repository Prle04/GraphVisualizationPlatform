# singletons.py
_plugin_service = None
_workspace_manager = None

def get_plugin_service():
    global _plugin_service
    if _plugin_service is None:
        from graphVisualization.use_cases.plugin_recognition import PluginService
        _plugin_service = PluginService()
    return _plugin_service

def get_workspace_manager():
    global _workspace_manager
    if _workspace_manager is None:
        from graphVisualization.use_cases.workspace_manager import WorkspaceManager
        _workspace_manager = WorkspaceManager()
    return _workspace_manager