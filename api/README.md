# graph-api

Core API package for the Graph Visualization Platform.

## What this package does
- Provides shared API models and interfaces used by plugins
- Defines graph-related domain classes
- Exposes plugin service abstractions for datasource integrations

## Requirements
- Python 3.9+
- `pip`

## Install (PowerShell)
Run these commands from the repository root (`GraphVisualizationPlatform`):

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .\api
```

## Reinstall after pyproject/code changes
```powershell
python -m pip install -e .\api --upgrade
```

## Package notes
- Package name is `graph-api`
- Dependencies are defined in `pyproject.toml`
- Build backend is `setuptools.build_meta`
