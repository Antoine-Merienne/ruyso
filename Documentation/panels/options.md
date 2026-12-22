# The Options panel

The panel on the right holds every setting of the selected node. Changes apply straight away: there is no OK button.

You can see it in [the picture of the Pipeline tab](pipeline.md).

## Change the kind of node

**Macro type** is the family and **Micro type** is the exact node. You can change either at any time: the node keeps its place, and its wires and settings wherever they still make sense.

## Fill in the settings

| Kind of setting | How it works |
|---|---|
| **A column** | Pick it from the list, which shows the columns that reach this node. |
| **Several columns** | Pick them one after the other. Picking a column again removes it. |
| **A file** | Click **Browse…**, or type the path. |
| **Colours and shapes** | The list shows what they look like. |
| **A tick box** | On or off. |
| **A slider** | Drag it. |

A warning under a setting means that the column does not exist, or is of the wrong type.

If the list of columns is empty, the node is not wired yet, or the step before it has not run.

## Settings that come and go

Some settings only appear when they are useful. For instance, `datetime_format` shows up once `parse_dates` is on. The node pages say so under *Shown when*.

## Find out what a setting does

Look the node up in the [A to Z list](../nodes/README.md). The documentation writes `color_by` where the panel shows **color by**.
