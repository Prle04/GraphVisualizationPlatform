# Graph Visualization Platform

A plugin-based graph exploration platform with a Django web UI.

The system is split into installable Python packages:
- Core API and graph domain model
- Platform/business logic layer
- Datasource plugins
- Visualizer plugins
- Django integration app

This README gives you a clean project skeleton. You can later add screenshots to the sections marked for visuals.

## Features

- Plugin discovery via Python entry points
- Multiple datasource plugins (JSON, Wikipedia)
- Multiple visualizer plugins (Block, Simple)
- Workspace-based graph sessions
- Graph operations through CLI/search/filter flow

## Repository Structure

```text
GraphVisualizationPlatform/
	api/                   # Shared graph API, models, plugin interfaces
	platform/              # Workspace and graph management logic
	datasource-json/       # JSON datasource plugin
	datasource-wikipedia/  # Wikipedia datasource plugin
	visualizer-block/      # Block/card style visualizer plugin
	visualizer-simple/     # Simple node-link visualizer plugin
	django/                # Django web application
	docs/                  # Documentation and screenshots
```

## Architecture Overview

1. Datasource plugin loads graph data.
2. Platform layer keeps workspace state and applies operations.
3. Visualizer plugin renders HTML/SVG content for graph views.
4. Django app orchestrates user interactions and plugin loading.

## Requirements

- Python 3.9+
- pip
- Virtual environment (recommended)

## Quick Start (Windows PowerShell)

From repository root:

Automatic install:

```powershell
.\scripts\installation\install.bat
```

Manual install:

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

## Quick Start (Unix/macOS)

From repository root:

```bash
chmod +x ./scripts/installation/install.sh
./scripts/installation/install.sh
```

## Run Django App

```powershell
cd .\django
python manage.py migrate
python manage.py runserver
```

Open: http://127.0.0.1:8000

## Plugin Entry Points

Datasource group: `graphVisualization.datasource`
- `json` -> `graphVisualization.json.datasource:JSONDataSource`
- `datasource_wikipedia` -> `wiki_plugin.wikipedia.datasource:WikipediaDatasource`

Visualizer group: `graphVisualization.visualizer`
- `block` -> `graphVisualization.block.visualizer:BlockVisualizer`
- `simple` -> `graphVisualization.simple.visualizer:SimpleGraphVisualizer`

## Screenshots 


![CLI](docs/screenshots/cli.png)

1. Picture Shows a graph from JSON datasource with console line showing and tree view

<br>
<br>

![Wikipedia Graph](docs/screenshots/wikipedia_graph.png)

2. Picture Shows a graph from wikipedia datasource

<br>
<br>

![BLOCK Visualization](docs/screenshots/block_visualization.png)

3. Picture Shows a graph with block visualization

<br>
<br>

![SIMPLE Visualization](docs/screenshots/simple_visualization.png)

4. Picture Shows a graph with simple visualization

<br>
<br>

![FILTER](docs/screenshots/filter.png)

5. Picture Shows filters and search being used and a choice beetwen which visualizators

<br>
<br>

## Package Documentation

- `api/README.md`
- `platform/README.md`
- `datasource-json/README.md`
- `datasource-wikipedia/README.md`
- `visualizer-block/README.md`
- `visualizer-simple/README.md`
- `django/README.md`

## Development Notes

- If you change plugin entry points or package metadata, reinstall that package in editable mode.
- Keep plugin identifiers stable to avoid breaking persisted workspace/plugin selections.

## Contributors

1. SV48/2023 Boško Vasilić
2. SV36/2023 Luka Prlinčević
3. SV35/2023 Anđela Bulatović
4. SV40/2023 Marko Milutin
