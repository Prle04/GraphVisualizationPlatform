# graph-django

Django web application for the Graph Visualization Platform.

## What this package does
- Hosts the web UI for graph exploration
- Loads datasource and visualizer plugins through entry points
- Manages workspaces, search/filter chips, and CLI command execution

## Requirements
- Python 3.9+
- `pip`
- Installed local packages:
  - `graph-api`
  - `graph-platform`
  - datasource plugins
  - visualizer plugins

## Install (PowerShell)
Run from repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
python -m pip install -e .\platform
python -m pip install -e .\datasource-json
python -m pip install -e .\datasource-wikipedia
python -m pip install -e .\visualizer-block
python -m pip install -e .\visualizer-simple
python -m pip install -e .\django
```

## Run
From `django` directory:

```powershell
python manage.py migrate
python manage.py runserver
```

App URL: http://127.0.0.1:8000

## Main routes
- `/` - main graph workspace page
- `/open-file/` - upload JSON file datasource input
- `/search-wikipedia/` - Wikipedia query datasource input
- `/cli/` - execute CLI graph commands

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\django --upgrade
```

## Package notes
- Package name: `graph-django`
- Dependencies are defined in `pyproject.toml`
- Build backend: `setuptools.build_meta`
