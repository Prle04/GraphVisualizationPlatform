# graph-platform

Core platform package for graph workspace and graph-state management.

## What this package does
- Provides workspace lifecycle management (`WorkspaceManager`)
- Keeps original/current graph state and operations (`GraphManager`)
- Supports search/filter chips and recomputation flow
- Executes CLI graph commands (`CLIParser`)
- Loads plugins from entry points (`PluginService`)

## Requirements
- Python 3.9+
- `pip`
- Local `graph-api` package from this repository

## Install (PowerShell)
Run from repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
python -m pip install -e .\platform
```

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\platform --upgrade
```

## Usage example
```python
from graphVisualization.use_cases.workspace_manager import WorkspaceManager
from graphVisualization.use_cases.graph_manager import GraphManager
from graphVisualization.use_cases.cli_parser import CLIParser

workspace_manager = WorkspaceManager()
workspace = workspace_manager.create_workspace()

manager = GraphManager()
parser = CLIParser()

# Example command format
_, output = parser.execute("create node --id=1 --property name=Alice", manager)
print(output)
```

## CLI command examples
```text
create node --id=1 --property name=Alice --property age=30
create node --id=2 --property name=Bob
create edge --from=1 --to=2 --weight=1
show nodes
search Alice
filter age >= 30
edit node --id=1 --property age=31
delete edge --from=1 --to=2
```

## Package notes
- Package name is `graph-platform`
- Dependencies are defined in `pyproject.toml`
- Build backend is `setuptools.build_meta`
