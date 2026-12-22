# The Log, the Problems, the Figures and the Documentation

Four tabs under the canvas: the **Log** says what ran, **Problems** says what went wrong and where to fix it, **Figures** shows your charts one at a time, and **Documentation** explains the node you are working on.

![The Problems panel](../images/screens/problems.png)

## Problems

Here, the file name has a typo (`citties.csv`). The first node is red, and the others are grey: they are fine, just waiting.

To fix a problem:

1. Click its line. The node is selected, and the faulty setting is outlined on the right.
2. Correct it. Ruyso tries again by itself, and the line goes away.

The red chip at the top right counts the problems, whichever tab you are on.

Click the small arrow at the end of a line for more detail. **Show technical details** gives the full message, with a **Copy** button: useful when [asking for help](../guide/troubleshooting.md#still-stuck).

**Several problems?** Start with the one furthest left in the pipeline. It often explains the rest.

## Log

One line per result, for example:

```
[Penguins] df = DataFrame(344 rows x 7 cols)
[Drop gaps] df = DataFrame(342 rows x 7 cols)
```

Read it as: the node *Penguins* gave a table of 344 rows and 7 columns, and *Drop gaps* removed two rows. A sudden fall in the number of rows is a good clue that something went wrong.

## Figures

![The Figures tab](../images/screens/figures.png)

Every chart of the last run, large, one at a time. They come in the order they sit on the canvas, from left to right.

- **‹ ›** in the top-left corner step to the previous and next chart. The left and right arrow keys do the same once you have clicked the tab. *2 of 2* says where you are, followed by the chart's node name.
- **Select a chart node** on the canvas and the tab jumps to its chart.
- **Zoom ↗** opens the chart in its own window, which you can make as big as you like.
- **Export...** saves the chart as a PNG or SVG image, or a PDF. The size and look follow the **Export** page of the [Preferences](preferences.md).

## Documentation

![The Documentation tab](../images/screens/help.png)

This documentation, inside the app. Select a node, and the tab explains it: what it is for, how to read its result, and every setting. Click the empty canvas to come back to the contents.

- Links open in the tab. **Back** returns to the previous page, and **Contents** to the start.
- **Open Online** shows the same page in your web browser, which is handy for printing.
- Press F1, or choose **Help ▸ Documentation**, to bring the tab forward from anywhere.
