# The Dashboard tab

Arrange your charts on a page, add titles and notes, then save it all as a PDF or an image.

![The Dashboard tab](../images/screens/dashboard.png)

## Add a chart

On the Pipeline tab, right-click a chart node and choose **Add to Dashboard**. This creates an [`export_to_dashboard`](../nodes/export.md#export_to_dashboard) node, and the chart appears here.

The chart stays linked to the pipeline: change the data, and it updates. The tag **· modified** means it is waiting for a run.

A table can go on the page too: draw it first with [`table_viewer`](../nodes/grapher.md#table_viewer).

## Add the rest

Use the icons on the left, the **Dashboard** menu, or a right-click on the page.

| | |
|---|---|
| **Add Title**, **Add Text Box** | Double-click the text to edit it. Drag the handle on its right edge to set the width. |
| **Add Shape** | Rectangle, rounded rectangle, ellipse, line, arrow or triangle. An arrow pointing at the key result does a lot for a chart. |
| **Add Image…** | A logo or a photo: PNG, JPEG, SVG, GIF, BMP or WebP. The picture is stored in your pipeline file, so you can move the original. |

## Change how things look

Click a block to see its settings on the right.

- **A chart:** the settings of the chart itself, the same as on the Pipeline tab. For its frame and background, right-click it and choose **Cosmetic Panel…**; **Options Panel…** takes you back.
- **A text, a shape or an image:** colours, borders, rounded corners and, for text, font and size.

Select several shapes to change them all at once.

## Arrange

| To… | Do this |
|---|---|
| select several blocks | drag a box around them |
| resize | drag the handle in the bottom-right corner |
| nudge | arrow keys; add Shift for bigger steps |
| line up, or space evenly | **Arrange ▸ Align…** or **Distribute…** |
| choose what is on top | **Arrange ▸ Bring to Front**, **Send to Back**… |
| duplicate | Cmd+D (Ctrl+D) |
| delete | Delete |
| stop a block from moving | **Lock Block**; **Unlock All** frees them |

Undo works here too, separately from the Pipeline tab.

## Save it

**Dashboard ▸ Exporter…** makes a **PDF** (sharp at any size, best for printing) or a **PNG** (an image, best for an email or a slide). The page fits its content; for a PDF, you can choose A4 or Letter in [Preferences](preferences.md#dashboard).

The page itself is saved with your pipeline, through **File ▸ Save**.
