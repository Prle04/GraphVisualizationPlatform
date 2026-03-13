# graph-visualizer-simple

Simple visualizer plugin for the Graph Visualization Platform.

## What this package does
- Provides a visualizer plugin named `simple`
- Renders graph as compact node-link diagram
- Outputs HTML via Jinja2 templates

## Requirements
- Python 3.9+
- `pip`
- Local packages from this repository:
  - `graph-api`

## Install (PowerShell)
Run from repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
python -m pip install -e .\visualizer-simple
```

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\visualizer-simple --upgrade
```

## Package notes
- Package name is `graph-visualizer-simple`
- Entry point group: `graphVisualization.visualizer`
- Entry point name: `simple`
- Entry point target: `graphVisualization.simple.visualizer:SimpleGraphVisualizer`
- Dependencies are defined in `pyproject.toml`
