# The Pipeline tab

This is where you build: you add nodes, wire them together, and watch the results appear.

![The Pipeline tab](../images/tutorials/1_first_chart.png)

| Where | What |
|---|---|
| centre | the **canvas**, with your nodes |
| right | the [Options panel](options.md): the settings of the selected node |
| bottom | the [Log, the Problems, the Figures and the Documentation](problems.md) |
| top right | **Run Pipeline**, the progress bar and the **auto** pill |

Drag the three small dots between two areas to resize them.

## Add a node

Right-click the empty canvas, choose **New Node**, then a family. The node appears under the pointer. Pick the exact one in the Options panel, under **Micro type**.

Faster: press Cmd+P (Ctrl+P on Windows and Linux), then a letter: `L` Data Loader, `T` Transformer, `M` Model, `S` Statistics, `G` Grapher, `E` Exporter.

## Wire nodes

Drag from a port on the right of one node to a port on the left of the next.

- An empty ring is a free port; a full disc is a wired one.
- One output can feed several nodes.
- While you drag, the wire turns red over a port it cannot join.
- To remove a wire, drag its end off the port and let go over the empty canvas.

## Work with nodes

| To… | Do this |
|---|---|
| select several | drag a box around them |
| rename | double-click the name |
| copy, cut, paste | Cmd+C, Cmd+X, Cmd+V |
| duplicate | Cmd+D |
| delete | Cmd+Backspace |
| undo | Cmd+Z |

On Windows and Linux, use Ctrl instead of Cmd.

Renaming is worth it: *Monthly total* says more than *resample_datetime* when you come back a month later.

## Move around

| | Trackpad | Mouse |
|---|---|---|
| move | two fingers | drag with the right button |
| zoom | pinch | wheel |

You can also hold Space and drag.

## Automatic runs

Ruyso runs your pipeline in the background after each change. The dot on each node shows the result:

| Dot | Meaning |
|---|---|
| green | done |
| blue | working |
| red | failed: see [Problems](problems.md) |
| grey | not run: an input is missing, or an earlier step failed |

Point at a dot for details. A half-built pipeline is fine: what is ready runs, and the rest waits.

Click the **auto** pill to turn automatic runs off, for example when a step is slow, and click again to turn them back on.

**Run Pipeline** (F5) runs everything and reports every problem. Steps that have not changed are reused. To recalculate them all, use **File ▸ Force Full Run**.

## Charts on the canvas

A chart node shows a preview underneath.

- **Click the preview** to open the chart in its own window. It stays up to date while you change settings.
- To see your charts large without opening windows, use the [Figures tab](problems.md#figures) under the canvas.
- **Click the small arrow** in the node's name bar to fold the preview away.
- **Right-click the node ▸ Add to Dashboard** to place the chart in your report.
