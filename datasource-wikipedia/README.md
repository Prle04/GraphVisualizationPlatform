# datasource-wikipedia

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
Run from repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
python -m pip install -e .\datasource-wikipedia
```

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\datasource-wikipedia --upgrade
```

## Package notes
- Package name is `datasource-wikipedia`
- Entry point group: `graphVisualization.datasource`
- Entry point name: `datasource_wikipedia`
- Entry point target: `wiki_plugin.wikipedia.datasource:WikipediaDatasource`
- Dependencies are defined in `pyproject.toml`
- Build backend is `setuptools.build_meta`
