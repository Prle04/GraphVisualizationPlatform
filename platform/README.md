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

# Graph Explorer CLI

Graph Explorer provides an interactive **Command Line Interface (CLI)**
that allows users to manipulate graphs directly from the console.

Using CLI commands you can:

-   create nodes and edges
-   edit graph elements
-   delete nodes and edges
-   search and filter graph data
-   clear the graph
-   inspect available commands

The CLI operates on the **currently active workspace graph**.

------------------------------------------------------------------------

# Available Commands

## 1. Create

Create new nodes or edges in the graph.

### Create a node

    create node --id=Marko

### Create a node with properties

    create node --id=Petar --property name=Petar --property role=Engineer

### Create an edge

    create edge --from=Luka --to=Ana

### Create a weighted edge

    create edge --from=Luka --to=Ana --weight=2

------------------------------------------------------------------------

## 2. Edit

Modify existing nodes or edges.

### Edit node properties

    edit node --id=Luka --property role=Manager

### Add multiple properties

    edit node --id=Luka --property age=25 --property role=Engineer

### Update edge weight

    edit edge --from=Luka --to=Ana --weight=5

------------------------------------------------------------------------

## 3. Delete

Remove nodes or edges from the graph.

### Delete a node

    delete node --id=Marko

⚠️ A node cannot be deleted if it still has connected edges.\
You must delete the edges first.

### Delete an edge

    delete edge --from=Luka --to=Ana

------------------------------------------------------------------------

## 4. Search

Search nodes using keywords.

### Search nodes

    search Luka

### Search using keywords

    search company

Example output:

    Found 2 node(s): Luka, Ana

------------------------------------------------------------------------

## 5. Filter

Filter nodes based on attribute values.

### Filter by numeric condition

    filter age > 25

### Filter by equality

    filter role = Engineer

### Filter by lower value

    filter salary < 1000

------------------------------------------------------------------------

## 6. Clear

### Clear graph
Remove all nodes and edges from the current graph.

    clear graph
    
### Clear console
Clear console view
    
    clear console

------------------------------------------------------------------------

## 7. Help

Display all available CLI commands.

    help

------------------------------------------------------------------------

# Command Syntax Summary

    create node --id=<id> --property key=value
    create edge --from=<id> --to=<id> --weight=<w>

    edit node --id=<id> --property key=value
    edit edge --from=<id> --to=<id> --weight=<w>

    delete node --id=<id>
    delete edge --from=<id> --to=<id>

    search <query>

    filter <attribute> <operator> <value>

    clear

    help

## Package notes
- Package name is `graph-platform`
- Dependencies are defined in `pyproject.toml`
- Build backend is `setuptools.build_meta`
