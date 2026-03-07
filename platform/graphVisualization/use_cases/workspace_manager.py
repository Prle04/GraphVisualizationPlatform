from .workspace import Workspace


class WorkspaceManager:

    def __init__(self):
        self.workspaces = {}
        self.active_workspace_id = None
        self.counter = 1

    def create_workspace(self):
        ws_id = f"workspace_{self.counter}"
        workspace = Workspace(ws_id)

        self.workspaces[ws_id] = workspace
        self.active_workspace_id = ws_id

        self.counter += 1

        return workspace

    def get_active_workspace(self):
        if self.active_workspace_id is None:
            return None

        return self.workspaces.get(self.active_workspace_id)

    def set_active_workspace(self, ws_id):
        if ws_id in self.workspaces:
            self.active_workspace_id = ws_id

    def get_all_workspaces(self):
        return list(self.workspaces.values())