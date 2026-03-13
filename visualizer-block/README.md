# graph-visualizer-block

Block visualizer plugin for the Graph Visualization Platform.

## What this package does
- Provides a visualizer plugin named `block`
- Renders graph nodes as rich block/card components
- Outputs HTML via Jinja2 templates

## Requirements
- Python 3.9+
- `pip`
- Local packages from this repository:
  - `graph-api`

## Install (PowerShell)
Run from repository root (`GraphVisualizationPlatform`):

```powershell
pip install -e .\api
pip install -e .\visualizer-block
```

## Reinstall after pyproject/code changes
```powershell
pip install -e .\visualizer-block --upgrade
```

## Package notes
- Package name is `graph-visualizer-block`
- Entry point group: `graphVisualization.visualizer`
- Entry point name: `block`
- Entry point target: `graphVisualization.block.visualizer:BlockVisualizer`
- Dependencies are defined in `pyproject.toml`
