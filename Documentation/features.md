# Menus, files and other features

- [Menus and shortcuts](#menus-and-shortcuts)
- [Your pipeline file](#your-pipeline-file)
- [Colours of your own](#colours-of-your-own)
- [Date patterns](#date-patterns)
- [Export to Python](#export-to-python)
- [Run a pipeline without the app](#run-a-pipeline-without-the-app)

## Menus and shortcuts

Shortcuts are written for a Mac. On Windows and Linux, use **Ctrl** instead of **Cmd**.

### File

| Entry | Shortcut | What it does |
|---|---|---|
| **New Window** | Cmd+N | Opens an empty pipeline in another window. |
| **Open…** | Cmd+O | Opens a saved pipeline. |
| **Open Recent** | | The last ten pipelines. **Clear Menu** forgets them. |
| **Close Window** | Cmd+W | Closes this window, and asks first if something is not saved. |
| **Save** | Cmd+S | Saves to the same file. Asks for a name the first time. |
| **Save As…** | Cmd+Shift+S | Saves under another name, or [as a Python script](#export-to-python). |
| **Run Pipeline** | F5 or Cmd+R | Runs everything, reusing the steps that have not changed. |
| **Force Full Run** | Shift+F5 or Cmd+Shift+R | Recalculates every step. Holding Shift while clicking **Run Pipeline** does the same. |

### Edit

| Entry | Shortcut | What it does |
|---|---|---|
| **Undo** | Cmd+Z | Undoes the last change. The Pipeline and the Dashboard each have their own history. |
| **Redo** | Cmd+Shift+Z | Puts it back. |
| **Preferences…** | Cmd+, | See [Preferences](panels/preferences.md). On a Mac, it is in the **Ruyso** menu. |

### Node

Available on the Pipeline tab.

| Entry | Shortcut | What it does |
|---|---|---|
| **New Node ▸ Data Loader** | Cmd+P, then L | Adds a node of that family. |
| **New Node ▸ Transformer** | Cmd+P, then T | |
| **New Node ▸ Model** | Cmd+P, then M | |
| **New Node ▸ Statistics** | Cmd+P, then S | |
| **New Node ▸ Grapher** | Cmd+P, then G | |
| **New Node ▸ Exporter** | Cmd+P, then E | |
| **Selected Node ▸ Delete Node** | Cmd+Backspace | |
| **Selected Node ▸ Copy**, **Cut**, **Paste** | Cmd+C, Cmd+X, Cmd+V | |
| **Selected Node ▸ Duplicate** | Cmd+D | Copies a node with its settings. |

### Dashboard

Available on the [Dashboard tab](panels/dashboard.md).

| Entry | What it does |
|---|---|
| **Add Title**, **Add Text Box** | Adds text. |
| **Add Shape** | **Rectangle**, **Rounded rectangle**, **Ellipse**, **Line**, **Arrow**, **Triangle**. |
| **Add Image…** | Adds a picture from your computer. |
| **Arrange ▸ Bring to Front**, **Bring Forward**, **Send Backward**, **Send to Back** | Chooses what covers what. |
| **Arrange ▸ Align Left**, **Align Centre**, **Align Right**, **Align Top**, **Align Middle**, **Align Bottom** | Lines up the selected blocks. |
| **Arrange ▸ Distribute Horizontally**, **Distribute Vertically** | Spaces them evenly. Select at least three. |
| **Duplicate Block** (Cmd+D) | Copies the selected blocks. |
| **Lock Block**, **Unlock All** | Stops a block from being moved by accident. |
| **Exporter…** | Saves the page as a PDF or a PNG. |

### Colormaps and View

| Entry | What it does |
|---|---|
| **Colormaps ▸ Colormap Designer…** | [Makes your own colours](#colours-of-your-own). |
| **Colormaps ▸ Colormap Manager…** | Chooses which colours the lists offer. |
| **View ▸ Theme** | **System** follows your computer; or choose **Dark** or **Light**. |
| **View ▸ Auto-run** | Turns automatic runs on or off, like the **auto** pill. |

### Help

| Entry | Shortcut | What it does |
|---|---|---|
| **Documentation** | F1 | Opens the [Documentation tab](panels/problems.md#documentation) under the canvas, at the selected node. |
| **Tutorials** | | Opens the list of tutorials there. |
| **Online Documentation** | | Opens this documentation in your web browser. |
| **Report a Problem** | | Opens the page where you can tell the authors about a bug, on GitHub. |

## Your pipeline file

**File ▸ Save** writes one `.json` file holding your nodes, their settings, the wires, the layout and the dashboard. The `•` in the window title means you have unsaved changes.

**Your data is not in the file**, only the path to it. To share your work, send the data too. The other person opens the pipeline, then points each loader at their copy with **Browse…**.

Results are not in the file either: they are recalculated when you open it.

## Colours of your own

**Colormaps ▸ Colormap Designer…** makes two kinds of colour set:

- **Continuous**, for numbers: a gradient. Click the bar to add a colour, drag a marker to move it, double-click it to change its colour, and press Delete to remove it.
- **Qualitative**, for categories: a list of separate colours.

The easiest way is to start from an existing set with **Seed from**, then adjust. Give it a name and click **Save**: it now appears in the list of every chart.

In **Colormap Manager…**, tick the sets you want in the lists and drag them into order.

Your colours stay on your computer. On another one, recreate them under the same name.

## Date patterns

A pattern describes how a date is written, so that Ruyso can read it or display it. Each `%` code stands for one piece:

| Code | Meaning | Example |
|---|---|---|
| `%Y` | year, four digits | 2024 |
| `%y` | year, two digits | 24 |
| `%m` | month number | 03 |
| `%b` | short month name | Mar |
| `%B` | full month name | March |
| `%d` | day | 15 |
| `%H` | hour, 0 to 23 | 14 |
| `%M` | minutes | 05 |
| `%S` | seconds | 30 |

Write everything else as it appears, spaces and slashes included:

| The date looks like | Pattern |
|---|---|
| 2024-03-15 | `%Y-%m-%d` |
| 15/03/2024 | `%d/%m/%Y` |
| 03/15/2024 | `%m/%d/%Y` |
| 15/03/2024 14:05 | `%d/%m/%Y %H:%M` |
| 15 March 2024 | `%d %B %Y` |
| 20240315 | `%Y%m%d` |

Careful: `%m` is the month and `%M` the minutes.

Displaying a date differently never changes it. It still sorts in time order.

## Export to Python

Choose **File ▸ Save As…**, then **Python script** as the file type. You get an ordinary `.py` file that does the same work, step by step: useful to check exactly what was done, or to hand over to someone who codes.

It is a copy. Your window keeps its own pipeline, and later changes are not added to the script.

To run the script, the other person needs Python 3.13 or 3.14, and Ruyso itself:

```bash
pip install ruyso
python my_pipeline.py
```

Colour sets you made yourself are not included.

## Run a pipeline without the app

For people comfortable with Python: a saved pipeline also runs from a script or a server, with no window.

```bash
pip install ruyso
```

```python
import ruyso_app.nodes
from ruyso_app.core.registry import NodeRegistry
from ruyso_app.engine.scheduler import PipelineScheduler
from ruyso_app.engine.serialization import load_graph

NodeRegistry.discover_package(ruyso_app.nodes)
outputs, errors = PipelineScheduler().run(load_graph("my_pipeline.json"))
```

`outputs` holds each node's results, and `errors` those that failed. See also [`examples/run_example.py`](../examples/run_example.py), and [Development](development.md) for the details.
