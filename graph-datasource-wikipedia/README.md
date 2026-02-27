# graph-datasource-wikipedia

Wikipedia datasource plugin for the Graph Visualization Platform.

## What this package does
- Provides a datasource plugin named `datasource_wikipedia`
- Loads Wikipedia pages as graph nodes
- Creates directed edges from page links

## Requirements
- Python 3.9+
- `pip`
- Local `graph-api` package from this repository

## Install (PowerShell)
Run these commands from the repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
python -m pip install -e .\graph-datasource-wikipedia
```


## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\graph-datasource-wikipedia --upgrade
```


## Package notes
- Dependencies are defined in `pyproject.toml`
- Current dependencies include:
  - `requests>=2.28`
  - `graph-api>=0.1`
