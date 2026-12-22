# Development

For contributors: how the code is organised, how to run the tests, and the design decisions behind the UI. Using the app needs none of this.

## Architecture

Visual data science pipeline builder: a node-graph desktop application
where each box defines a step (load, clean, model, visualize) of a
Python data science pipeline.

The codebase is split into three independently testable layers:

| Layer | Package | Depends on | Status |
|---|---|---|---|
| 1. Node model | `ruyso_app.core`, `ruyso_app.nodes` | pydantic (+ the libs each node uses: pandas, geopandas, mapclassify, scikit-learn, statsmodels, scipy, matplotlib, seaborn) | done |
| 2. Execution engine | `ruyso_app.engine` | Layer 1, networkx, joblib | done |
| 3. UI | `ruyso_app.ui` | Layers 1 & 2, PySide6, NodeGraphQt | done (beta) |

Layers 1 and 2 have **no dependency on any GUI toolkit**: a pipeline
can be built, validated, and executed entirely from a script or the
command line, with nothing installed beyond `pip install -e .`.

## Setup

```bash
# Core + engine only (no GUI toolkit installed):
pip install -e ".[dev]"

# Everything, including the desktop UI:
pip install -e ".[dev,ui]"
```

## Launching from source

```bash
python -m ruyso_app.ui
```

## Running the test suite

```bash
pytest -q
```

The `tests/ui/` suite requires the `ui` extra (PySide6 + NodeGraphQt).
It runs fully headlessly — no display server is needed, including in
CI — via the Qt "offscreen" platform plugin:

```bash
QT_QPA_PLATFORM=offscreen pytest -q
```

## Project layout

```
src/ruyso_app/
├── core/     # Node/Port/NodeParams contracts + NodeRegistry
├── nodes/    # Concrete nodes (file + geo loaders, transforms, models, viz, export)
├── engine/   # PipelineGraph, serialization, cache, scheduler, codegen, errors
├── structural/ # Structural models: equation parser, numpy codegen, samplers (GUI-free)
└── ui/       # NodeGraphQt canvas, property forms, main window
```

## Updating this documentation

The booklet is written for people who are new to data; this page is the only one for developers. It lives beside the code and is checked by the test suite (`tests/ui/test_documentation.py`).

The app shows it too, in the **Documentation** tab under the canvas (`ui/help_panel.py`), at the selected node's section. `setup.py` copies the pages and pictures into the wheel as `ruyso_app/docs`, and `packaging/ruyso.spec` into the desktop build; a source checkout reads `Documentation/` directly. That puts three constraints on the pages:

- Qt draws the Markdown but gives headings no anchors, so `page.md#anchor` is served by cutting that heading's section out of the page. Every link must point at a heading that exists, which the check enforces.
- Links between pages stay relative. A link that leaves `Documentation/` opens on GitHub.
- Qt ignores `<details>`; the panel shows its content unfolded. Avoid any other HTML.

The prose is written by hand. Names, defaults, choices and "shown when" come from each node's `params_schema`, so they cannot drift: they sit between `<!-- gen: … -->` and `<!-- /gen -->`, and must not be edited by hand.

| You changed… | Update |
|---|---|
| a node's setting | its sentence in `settings.toml` |
| or added a node | a ``### `node_type` `` heading, a one-sentence summary, some advice, and `<!-- gen: node node_type -->` on its family's page, plus `settings.toml` |
| or added a Grapher | the same, plus a recipe in `CHARTS` (`pictures.py`) |
| a menu or a shortcut | `features.md` |
| a preference | `panels/preferences.md` |
| how the app looks | redraw the pictures |

```bash
.venv/bin/python Documentation/build.py            # refresh the generated parts, then check
.venv/bin/python Documentation/build.py --check    # only check
.venv/bin/python Documentation/build.py --images   # redraw every picture (needs the [ui] extra)
```

The check fails on an undocumented node or setting, on text for something that no longer exists, on a missing or unused picture and on a dead link. It cannot tell whether a sentence is true: run the node before describing it.

## What a run reports

`PipelineScheduler.run()` / `run_available()` return a **`RunReport`**
with three parts, because a run has three outcomes and only two of them
used to be reported:

- `.outputs` — nodes that ran cleanly, mapped to their output dicts.
- `.errors` — nodes that raised, mapped to a **`NodeError`**
  (`engine/errors.py`).
- `.blocked` — nodes that never ran, mapped to *the node that caused
  it*, or `None` when the node simply is not wired up yet. These
  previously appeared in neither dict, so a run that stopped a third of
  the way through reported one failure and said nothing at all about
  the steps it skipped. `.unwired` is the subset with no cause.

The report unpacks as `(outputs, errors)`, so existing two-value
callers are unaffected.

A `NodeError` carries a one-line `title` (what `str()` returns), a
longer `detail`, the `kind` (`param` / `input` / `runtime` / `blocked`),
the `field` at fault when one can be identified — so the UI can point at
the right row of the Options panel — and the original traceback in
`raw`. `errors.translate()` rewrites pydantic, pandas, sklearn and OS
exceptions as sentences about settings and columns rather than about
Python: *"The "columns" setting expects a list of values, not the text
'nope'."* rather than pydantic's `[type=list_type, input_value='nope'…]`
dump. Anything it does not recognise falls through to
`TypeName: message`, exactly what was shown before, so an unmodelled
failure is never made worse.

## Why an auto-run is fast

Auto-run fires after every parameter edit, and 31 nodes — every grapher,
every export — opt out of the joblib disk cache, so each background run
used to re-render every figure on the canvas even when the edit was
three steps away. `engine/run_cache.py` works one level up from joblib:
instead of "have I computed this function on these arguments", it asks
**"has anything that feeds this node changed since I last ran it"**,
using the transitive signatures from `engine/signatures.py`. When the
answer is no, the node's previous outputs are handed back and it never
runs at all.

```
cold                 ran 6: load, plot0…plot4
untouched            ran 1: load
edit plot2's params  ran 2: load, plot2
delete plot4         ran 1: load        (its cache entry is pruned)
```

Design points, each load-bearing:

- **One entry per node**, keyed by node id, holding its latest
  `(signature, outputs)`. The cache is never larger than the graph and a
  deleted node's entry is pruned on the next run — entries hold
  DataFrames and figures, so a signature-keyed history could quietly
  reach hundreds of megabytes.
- **Loaders and exports always execute.** A loader because a file can
  change on disk under an unchanged path; an export because its value
  *is* the side effect, so skipping it means a deleted output file is
  never rewritten.
- **What a loader read is folded into what its dependents key on**
  (`run_cache.content_token`). Re-running the loader is not enough on its
  own: a signature is built from node types, parameters and wiring, none
  of which move when a CSV is edited under the same path — so everything
  downstream would keep serving results computed from the old file while
  the loader happily read the new one.
- **A hit is only served once the inputs are known to be available**, so
  a node whose loader has just started failing is reported blocked
  rather than showing yesterday's data under a red node.
- **Run Pipeline reuses the same cache; Force Full Run passes none**
  (Shift+F5), which is the way to force genuine re-execution — rewriting
  exports, redrawing every figure.
- **The worker gets a snapshot, not the live cache.**
  `AutoRunController.interrupt()` calls `QThread.terminate()`, which
  kills the thread at an arbitrary instruction; the snapshot is adopted
  as the live cache on the GUI thread only once a run reaches
  `_on_worker_done`, so a terminated run costs one wasted pass and
  nothing else.

A reused node's outputs come back **by identity** — no node in `nodes/`
mutates its input in place — and the UI leans on exactly that to skip
the work of drawing a figure it has already drawn: `FigureThumbnail`
does not re-rasterise, and the Dashboard does not re-serialise to SVG,
when the `Figure` object is the same one as last time. Serialising a
figure to SVG is the most expensive thing the Dashboard does, and it
used to happen on every background run.

The on-canvas figure previews cost nothing while the canvas is idle, and
nothing extra while it moves: each card is a scene item re-placed by its
node's own geometry notification, so there is no timer at all. (They were
widgets over the `QGraphicsView`, re-placed by a timer that first ticked
16 times a second for the life of the app and was later throttled to run
only during interaction — and still trailed a dragged node.)

## Visual design decisions

The UI is being reworked to match the `ruyso_ui_principles` mockups in
phases. Decisions taken so far (spec section 8):

- **Macro types & palette.** The six macro types are `loading`,
  `transform`, `model`, `statistics`, `grapher`, `export` (`viz` was
  split into `grapher` + `statistics`). Each maps to one Matplotlib
  *tab10* color, identical in both themes so a node stays recognizable
  across a theme toggle; the map is in `theme._MACRO_TYPE_COLORS`.
  Every macro type now has at least one concrete node (a macro type
  with none would show its "New Node" entry **disabled** rather than
  omitted or crashing).
- **Palette hex values.** Dark and light chrome palettes are the
  `DARK_THEME` / `LIGHT_THEME` dataclasses in `theme.py` (window,
  panel, text, border, accent, canvas-background values).
- **Options panel background.** A lightened, ~92%-opaque tint of the
  selected node's macro-type color (`theme.options_panel_background`),
  falling back to an opaque panel color when nothing is selected.
- **How a node is drawn** (`ui/node_item.py`, a `NodeItem` subclass
  handed to every generated class as its `qgraphics_item`). NodeGraphQt
  fills the whole node with its colour; here the body is the **theme's
  panel colour** in both themes, so a node is a card like every other
  surface, and the **macro-type colour is a thick contour** (2.0 units,
  3.2 selected) plus the **name bar, which fills with it only while the
  node is selected**. That fill is the text item's own box, so it stops
  right below the name rather than at the port row NodeGraphQt measures
  to. Unselected, the name bar is just the top of the card — no divider,
  no tint — so the fill is unmistakable. Corners are 12, a little
  rounder than the 8 the QSS uses, which a node at this size carries
  well. The name and the port labels take the theme's text
  colour; the name flips to whatever reads on the macro colour while
  selected (`node_item.readable_on` — white on the blue loader,
  near-black on the orange transform), which is why
  `_set_text_color` is overridden rather than called once: NodeGraphQt
  re-applies its own white-on-dark default from `draw_node`.
- **Fonts.** `Helvetica, Arial, sans-serif` everywhere except the run
  console and any library/class name, which use
  `Consolas, Menlo, 'Courier New', monospace`.
- **Node creation is right-click**, not a left-click popup: the empty
  canvas shows a centered `+` and "Right-click to add a node".

- **Ports and links** are drawn by `ui/wiring.py`, not by NodeGraphQt's
  own palette (teal ports, orange links, cyan when selected, yellow on a
  selected node's links — none of it related to either theme). A **port**
  is the theme's `wire_color`, plain white on the dark theme and plain
  black on the light one: a hollow ring while nothing is plugged in, a
  solid disc once something is, so wiring state reads without a second
  colour; hovering it takes the accent. A **link** is that same colour at
  rest and the **accent** while it is selected or while either end's node
  is, so selecting a node lights its whole neighbourhood. A link **being
  dragged** is its origin node's macro-type colour *desaturated* — that
  node's colour, visibly not yet a connection — turning red over a target
  it cannot attach to. The mid-link **direction arrow** is 3.5 units
  (NodeGraphQt's is 6) and **solid in the link's colour**; upstream fills
  it with `color.darker(200)` inside a `color` outline, which is what
  made it read as two-tone.

  Ports go through NodeGraphQt's supported hook (`add_input(...,
  painter_func=)`): its own `PortItem.paint` consults a port's colour
  only while the port is idle, and falls back to hard-coded enum colours
  as soon as it is hovered *or connected*. Links have no such hook —
  `PipeItem` hard-codes those colours inside `reset` / `activate` /
  `highlight` — so those methods are patched on the class, the way
  `canvas_grid.py` patches the dot grid. Each patched method reads the
  theme as it runs, so a dark/light toggle only needs `refresh_wiring()`.

## Visual design internals

To change how the app looks (colors, node macro-type colors, window
stylesheet, fonts), edit `src/ruyso_app/ui/theme.py` — it is the only
file that needs touching for purely visual changes.

**Popups — dropdowns and menus — need one thing QSS cannot express.**
A widget that paints an opaque window covers up its own
`border-radius`, so a rounded rule produced square corners. A
`QComboBox` popup is two nested widgets — a `QComboBoxPrivateContainer`
(a plain top-level `QFrame`) wrapping the list view — and QSS reaches
only the view, so a rounded list sat inside a square, usually wider,
frame; a `QMenu` is one widget with the same problem.
`theme.install_combo_popup_styler()` installs one application-wide event
filter that makes each of them frameless and translucent the first time
it is polished, leaving just the rounded card. It hooks `Polish`
rather than `Show` on purpose: `setWindowFlags` hides an already-visible
widget, so restyling on show would close the popup as it opened.

The same filter **clears a menu's own stylesheet**. NodeGraphQt's
`BaseMenu` sets a hard-coded dark one in its constructor, and a
widget-local stylesheet beats the application's — which is why the
canvas "New Node" menu used to look nothing like the rest of the app.

A popup — a dropdown list or a menu, they are the same kind of floating
card — is painted in `Theme.popup_background`: **white** in the light
theme, one step brighter than the panel it opened from, and the panel
colour in the dark theme, which has nowhere brighter to go. Rows take a
rounded overlay on hover rather than an edge-to-edge highlight
(`show-decoration-selected: 0`).

That filter also gives each dropdown **`ui/popup_delegate.py`**. Qt
draws combo rows with a private delegate that hands the *combo box* to
the style as the widget being painted, so under a stylesheet every row
resolved against the `QComboBox` rule and came out wearing the closed
combo's own bordered box — the white rectangle that appeared over the
list. A plain `QStyledItemDelegate` draws them as view items. It has to
draw **separators** itself (Qt marks them in
`AccessibleDescriptionRole` and leaves them to that combo delegate),
with a size hint small enough that the stylesheet's item `min-height`
cannot inflate one into a blank row. A combo that already has a
delegate of its own — the colormap and marker swatches — keeps it.

**Panes are divided by a grip, not a band.** A `QSplitter` handle paints
nothing but three dots (`assets/grip-*.svg`, a true mid-grey that reads
on both themes — a border-coloured line was invisible on the light one),
so the Log/Problems strip butts straight against the canvas and the drag
target sits on the strip's own top edge. The Table tab's description
panel scrolls, and a splitter cannot divide something that scrolls, so
its two variable tables get the same affordance from
`ui/height_grip.py`. That grip is a **cap, not a height**: a table stays
exactly as tall as its rows, and the grip only appears once there are
more rows than fit, deciding how much of the panel that table takes
before it scrolls inside itself (double-click resets it). Resizing
happens only while a drag is in progress — acting on every mouse-move
sent the table to an arbitrary height as the pointer crossed the grip,
because a hover move carries no press to measure against. The height is
set in one place for the same reason the first attempt broke: the panel
setting a fixed height while `_fill_stat_table` set a maximum left
`min > max`, and Qt's layout then stacked the sections over each other
— which is what put the second table far below its own title. The canvas itself is frameless — NodeGraphQt
wraps the viewer in a `QTabWidget` whose constructor paints its own
near-black background, which showed as a black band around the canvas on
the light theme; `PipelineCanvas.widget` clears that stylesheet on the
way out (doing it in `__init__` builds the wrapper for canvases nobody
shows, which reintroduces the exit-139 teardown crash in the tests).

**The canvas grid** is small round dots 25 scene units apart
(`ui/canvas_grid.py`), replacing NodeGraphQt's 5-px hard squares 50
units apart. It is a monkey-patch of `NodeScene._draw_dots`: the scene
is built inside NodeGraphQt's viewer with no hook to substitute a
class, and swapping the scene afterwards would orphan the live-pipe
items already parented to it. The dot colour is derived from the canvas
background, so the grid stays a hint in both themes rather than the
fixed near-black NodeGraphQt ships.

## How each part of the UI works

### Changing a node's type

**Micro-type change after creation = recreate.** Node classes are
fully typed at instantiation (ports/params differ per micro type),
so changing the Options dropdown deletes the node and builds a new
one in place, keeping its name, position, every still-valid wire,
and any parameter whose field name is shared. See
`ui/node_editing.py`.

### Status dots

`run_available()` also tells **`blocked`** (something upstream failed)
apart from **`unwired`** (a required input has nothing plugged in).
Both draw a grey dot; only the tooltip differs. Conflating them made a
canvas someone was still assembling look like a broken pipeline.

That dot is **drawn with the node** (`ui/node_item.py`), not set as a
pixmap on NodeGraphQt's icon slot, so it stays a circle however far you
zoom in — the 16-px bitmap it used to be went visibly blocky. It is
drawn rather than added as a child `QGraphicsEllipseItem`: a child item
is destroyed with its C++ parent while the Python wrapper is still
held, and collecting that wrapper afterwards segfaults in NodeGraphQt's
`QUndoStack` teardown. `ui/node_status.py` keeps the pixmap path as a
fallback for a node that is not ours.

### Figure previews

**On-canvas figure preview** is a **card in the canvas scene**
(`ui/preview_card.py`), not a widget over it. It is re-placed from the
node item's own `itemChange` (`ItemPositionHasChanged`, plus
`draw_node` for a resize — `ui/node_item.py`), so it moves in the same
frame as its node: the widget it replaced was re-placed by a 60 ms
timer and, measured over a 60-frame drag, sat off its node in 44
frames (a 0 → 6 → 12 → 18 px sawtooth); the card is off in none. It is
stacked at z 0 — above the wires, below every node — so it never
covers a neighbouring node. It is a *scene-owned* item rather than a
child of the node: a child item is deleted with its C++ parent while
Python still holds the wrapper, and collecting it afterwards segfaults
in NodeGraphQt's `QUndoStack` teardown.

It is drawn as a rounded card in the theme's panel colour with a
hairline border (the node keeps the macro-type colour as its
identity), around the figure on its own **white plate, as it will
export**; before a run, a muted placeholder line. The figure is a
**bitmap at the resolution it is shown at**: the plate's on-screen
width × the device pixel ratio, rounded up to a power of two
(`preview_card.raster_bucket`, 128–2048 px), re-rendered 150 ms after a
zoom settles rather than on every frame of a pinch. The old thumbnail
was scaled at *logical* size and shown on a 2× screen, which is why its
tick labels were unreadable. An unchanged `Figure` object is never
rasterised again, and a new one is rendered for the zoom the card was
last *painted* at rather than for 1:1 — auto-run hands back a new
figure after every edit, so rendering each at 1:1 left a zoomed-in card
blurry after every change. A card asks for a re-render only when the
size it needs actually changes: asking on every paint let unrelated
repaints (a status-dot animation, a hover) keep restarting the
debounce, so the re-render always ran a zoom step late. `figure_to_pixmap` goes through `savefig` with an
explicit dpi rather than wrapping the figure in a `FigureCanvasAgg`,
which would replace the canvas of a figure also open in a window.

**Collapsing**: a chevron at the right of a figure node's name bar
(drawn by `RuysoNodeItem`, pointing down while the card shows and right
while it is collapsed) hides that one card; Preferences ▸ Appearance
still turns them all off. The flag lives on the node item, so it
survives delete + undo, and is saved in the document's `canvas` section
(`ui/graph_bridge.canvas_layout` / `apply_canvas_layout`) with every
node's position. It pushes no undo command — a Python `QUndoCommand` is
exactly the teardown-crash area — so `MainWindow` marks the document
modified with a flag of its own.

Clicks on a card or a chevron are taken in a **viewport event filter**,
before NodeGraphQt sees them: its viewer treats anything that is not a
node or a wire as empty canvas and starts a rubber band without ever
handing the press to the scene. A click acts on release over the same
target, like a button. Clicking a card:
- **selects its plot node**, so the Options panel shows that figure's
  parameters while you look at it. The click is *accepted*: letting it
  fall through (`QWidget.mousePressEvent` ignores the event) reached
  the NodeGraphQt viewport, which read it as a click on empty canvas
  and cleared the selection — opening a figure used to blank its own
  options.
- **raises one `FigureWindow` per node**, hidden on close and reused,
  rather than stacking a new window per click.
- opens it at a **stable size**: the figure's own `fig_width` ×
  `fig_height` at a fixed 100 dpi, memoised on the figure and clamped
  to 90 % of the screen. It must not read `figure.get_dpi()`: attaching
  a `FigureCanvasQTAgg` rewrites the figure's dpi to
  `devicePixelRatio × dpi`, and the ratio is only 2.0 once the widget
  is on a Retina screen — so the same plot opened at 650×450, then at
  1300×900 ever after. (Not reproducible offscreen, where the ratio is
  always 1.0; the test applies the mutation by hand.)
- an already-open window **follows re-renders**, so editing the plot's
  params updates the big figure live.

### Undo

Edit ▸ Undo / Redo are driven by NodeGraphQt's own
`QUndoStack` — it already records node creation, deletion, wiring and
every `set_property`, so a parameter edit is as undoable as a deleted
node. Two details make it usable: selecting a node is pushed with
`push_undo=False` (`BaseNode.set_selected` would otherwise stack a
command per node and the first few `Ctrl+Z` presses would only undo
selections), and the resync that rebuilds the Options form hangs off
the undo/redo *actions*, not off the stack's `indexChanged` — the
latter fires on every ordinary edit too and would rebuild the form out
from under the widget being typed in. Opening a pipeline clears the
history, so an undo can never unbuild the file you just opened.

### The Table tab

**The Table tab keeps showing the last successful run.** Editing the
pipeline afterwards does not blank the tables; instead a step whose
type, parameters or wiring changed since that run — or anything
downstream of such a step — is tagged **· modified** (pale yellow)
in the navigator, so a stale table is never mistaken for the current
result. Detection lives in `ui/run_snapshot.py`; the snapshot is
reset when a pipeline file is opened.

### The Dashboard

Beyond figures and captions, the canvas takes **shapes** — rectangle,
rounded rectangle, ellipse, line, arrow, triangle — because boxing a
region, circling a result and pointing at it is how a plot becomes an
argument. `ui/dashboard_shapes.py` carries two geometry models in one
class: an *area* is a rect resized from its bottom-right corner, a
*line* is two endpoints with a handle each, which is the only way to
aim one.

The **Add Shape** and **Arrange** menus are built once, in
`ui/dashboard_menus.py`, and filled into all three places that offer
them — the Dashboard menu, the canvas right-click and the left tool
strip — so the three cannot list different commands. The canvas menu is
built by `DashboardPage.build_context_menu()` apart from showing it,
because `exec` blocks until someone clicks: a menu only ever built
inside the handler is a menu no test can look at, which is how it came
to be raising `NameError` on every right-click.

**Arranging** (`ui/dashboard_layout.py`, pure functions over items):
z-order, align on six edges, distribute, nudge with the arrow keys
(Shift for 10px), duplicate, lock. Alignment works on each block's
`visual_rect`, **not** its `sceneBoundingRect` — the latter includes the
padding an item reserves for its selection handles, 15px for a shape
against 3px for a figure, so aligning on it would leave the two twelve
pixels out of line while both claimed to be aligned.

**Undo.** The canvas has its own `QUndoStack`, and Edit ▸ Undo routes to
whichever tab is in front — without that, editing the dashboard and
pressing `Cmd+Z` would quietly undo something on the Pipeline tab, which
is worse than a shortcut that does nothing. Rather than a command class
per operation, each one records the scene either side of itself
(`ui/dashboard_undo.py`): a dashboard holds tens of items, so a snapshot
is cheap, and one mechanism covering add / move / resize / restyle /
reorder / lock / delete is far less to get wrong than seven inverses.
Snapshots hold the item **objects**, so undoing a delete puts back the
same figure with its rendered SVG still in it, not a blank one waiting
for the next run.

**Multi-select restyles as a group** — selecting five shapes and setting
one colour changes all five, which is most of why the inspector exists.
A mixed selection of kinds has nothing in common to edit, so it falls
back to the placeholder.

**Locking** makes a block untouchable: not selectable, movable,
resizable or deletable. Since a locked block cannot be selected, it
cannot be unlocked from its own inspector either — **Dashboard ▸ Unlock
All** is the way back.

**The layout is saved with the pipeline**, in a `dashboard` section of
the same JSON file, so sending someone a pipeline sends the report with
it:

```json
{
  "nodes": [ … ],
  "connections": [ … ],
  "dashboard": {"version": 1, "items": [
    {"type": "figure", "pos": [20, 80], "z": 0,
     "state": {"export_node_id": "Board 1", "title": "Sales by region", …}},
    {"type": "shape", "pos": [300, 40], "z": 1, "state": {"kind": "arrow", …}}
  ]}
}
```

- `graph_to_dict` / `graph_from_dict` stay **pure graph** and never see
  the key, so hand-written files, `examples/*.json` and the headless CLI
  are untouched. `save_document` / `load_document` add the sections; the
  key is only written once the canvas has something on it, and a section
  a future version adds is carried in and out rather than stripped.
- **The rendered picture is not stored** — it comes back from running
  the pipeline, and a stale image on disk would be worse than none. A
  figure block is saved by its **export node's name**, which is what
  re-binds it to the same block (not a duplicate) on the next run; until
  then it wears the "· modified" tag. A block whose node is missing
  stays put and tagged, exactly as when that node is deleted live.
- **Dashboard edits count as unsaved work** — the title's `•` and the
  close prompt watch both undo stacks, because an hour of layout is as
  losable as an hour of wiring.
- **Opening a document replaces the document**: a file with no
  `dashboard` section clears the canvas, so blocks cannot bleed from one
  pipeline into the next and be saved into it.

A block describes itself through the same `capture_state` /
`apply_state` pair the undo snapshots use — saving a layout and undoing
an edit are the same question, so there is one description of a block
rather than two that could drift apart.

### The Structural Model tab

`ui/structural_page.py` holds no state of its own: the equations are the node's `equations` parameter, written back after a pause in typing or when the editor loses focus, so they are saved and undoable like any other. Creating a `structural_model` node switches to the tab; opening a pipeline that contains one does not.

### Problems instead of dialogs

Failures land in a **Problems** panel beside the run log on the Pipeline
tab, not in a modal dialog. A `QMessageBox` holding `str(exception)`
interrupted the work, said nothing actionable, and was gone the moment
it was dismissed; a panel stays until the problem does, reads as a
sentence, and leads to the node it is about.

- **Only nodes that actually raised get a row.** Blocked nodes are left
  to the canvas's grey dots and their tooltips: one bad parameter can
  block eight steps, and eight rows saying so would bury the one row
  that matters. A graph too broken to run at all has no node to blame,
  so it gets a single pipeline-wide row.
- **Auto-run fills it live**, so a mistake shows up as you make it
  rather than waiting for a Run — silently, as auto-run always has been:
  no dialog, no log spam, just the panel and a red chip in the tab band.
  The chip is hidden when there is nothing wrong.
- **Clicking a row selects that node** and outlines the offending
  setting in the Options panel. The outline clears the moment you edit
  that field — it points at the thing to fix and must not argue with a
  value you have already changed; whether the edit *worked* is the next
  run's answer.
- **Modals survive only for file actions you invoked** — Open, Save,
  Export script, Export dashboard. You asked for a thing and it did not
  happen, and a failed Save reported only in a panel on another tab is
  a good way to lose work.

### Preferences

`engine/settings.py` holds them because several are read with no window
open: the disk-cache budget by `engine/cache.py`, the plot style and
font by `nodes/viz.py`. A headless run honours the same preferences the
app does. `DEFAULTS` is the single source of truth for what exists and
what type it is — an unknown key is refused on write, and a stored value
of the wrong type is ignored on read, so a hand-edited or
newer-version settings file degrades to defaults instead of breaking
the app.

Four things are worth knowing:

- **Changes are staged.** Editing a control writes to a pending dict;
  OK or Apply commits, Cancel drops it. Unlike the colormap dialogs,
  several of these (font size, accent, grid) change how the whole app
  looks the instant they land.
- **Chart / Export / Data defaults seed *new nodes*** — applied at
  creation by `ui/node_defaults.py`, not by rewriting schema defaults.
  Existing nodes keep their values, and `pipeline_to_canvas` suspends
  seeding entirely: a file's unmentioned parameter means the node's own
  default, the same on every machine, rather than "whatever this person
  prefers".
- **Blank or 0 means "leave each node's own default alone."** The
  graphers deliberately use eight different figure sizes (one is a
  6.0×2.2 strip), so a single figure-size preference applied to all of
  them would flatten choices their authors made on purpose. Set one and
  it wins everywhere; leave it at 0 and nothing is overridden.
- **The disk-cache budget is applied at startup, on a background
  thread.** joblib 1.5 dropped `bytes_limit` from `Memory.__init__`, so
  it has to be an explicit `reduce_size` pass, and that walks the whole
  directory — not something to do on the way to seeing a result. The
  cache may drift over its budget during a long session; it is a disk
  allowance, not a hard ceiling.

The window also behaves like a document: the title names the open file
and gains a `•` while there are unsaved edits (which is exactly "the
undo stack has moved since the last save", straight off `QUndoStack`),
and closing with unsaved work prompts unless that preference is off.

### Toolboxes

A family is defined by its **modules**, not by node category, because
that is the granularity an import can be skipped at — and the two do not
line up: `models.py` holds one transform node among its model nodes, and
geo spans three modules across three categories.

Switching one off does two things. It **shortens the menus** at once:
`node_factory.core_node_types_by_category` filters by the enabled set,
and the New Node menu, the canvas menu and the micro-type dropdown all
read that one function, so they narrow together. And it **skips the
import** at the next launch, via
`NodeRegistry.discover_package(only=…)` — measured, dropping geo takes
node discovery from **671 ms to 451 ms** and means geopandas and pyproj
are never imported at all. Only geo carries real weight; statistics and
ML together add ~25 ms, because pandas and numpy arrive with
`transforms` regardless. The page says so, since the menu change is
immediate and the load-time change is not.

Two edges are handled. A family the canvas is **using cannot be switched
off** — the dialog names the nodes and refuses, rather than letting you
create a pipeline you cannot reopen. And opening a pipeline whose nodes
come from a switched-off family **offers to switch it back on**, naming
the family; declining leaves both the preference and the canvas alone.

The filter lives in `node_factory`, never in `NodeRegistry`: the
registry is the truth about what the app *has*, and a preference about
what to show is not its business.

### Datetime display formats

A datetime column is *always* a real
`datetime64` column, never a formatted string — that is what keeps
`sort` chronological, `resample_datetime` / `diff` able to do
arithmetic, and the time-series graphers able to place points on a
date axis. Formatting is therefore a **rendering** concern, applied at
the edge and never to the data. `core/dtformat.py` owns the
convention: a node that knows how its column should read (such as
`combine_datetime` with only year + month mapped) records a
`strftime` pattern in `DataFrame.attrs`, which pandas carries through
copies, filters, sorts, merges and resamples, so the format survives
the pipeline with no node forwarding it by hand. Where nothing was set
explicitly the format is **inferred**: the coarsest ISO pattern that
loses nothing, so a column of whole days renders `2020-02-01` rather
than dragging a meaningless `2020-02-01 00:00:00` across every row.
Two places honour it — the Table tab's cell renderer
(`ui/dataframe_model.py`) and a time-series plot's x-axis ticks
(`nodes/viz.py::_apply_time_ticks`). The axis takes only an
*explicitly set* format, since an inferred one would override
matplotlib's `ConciseDateFormatter`, which reads better on an
automatic axis.
