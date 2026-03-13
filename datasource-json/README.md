# datasource-json

JSON datasource plugin for the Graph Visualization Platform.

## What this package does
- Provides a datasource plugin named `json`
- Loads graph data from JSON files
- Supports flexible JSON structures with node/edge inference
- Applies scalar type parsing for common value types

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
python -m pip install -e .\datasource-json
```

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\datasource-json --upgrade
```

## Package notes
- Package name is `datasource-json`
- Entry point group: `graphVisualization.datasource`
- Entry point name: `json`
- Entry point target: `graphVisualization.json.datasource:JSONDataSource`
- Dependencies are defined in `pyproject.toml`
