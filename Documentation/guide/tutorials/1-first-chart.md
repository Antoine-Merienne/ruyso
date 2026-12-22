# 1. Your first chart

You will load a table, remove its incomplete rows and draw a chart. No file needed: the data comes with Ruyso.

**The question:** can you tell three species of penguin apart by the shape of their bills?

![The finished pipeline](../../images/tutorials/1_first_chart.png)

## 1. Load the data

1. Right-click the empty canvas and choose **New Node ▸ Data Loader**. A blue box appears.
2. In the Options panel on the right, set **Micro type** to `example_data`.
3. Set **dataset** to `seaborn/penguins`.

The dot on the node turns green: the data is loaded. Open the **Table** tab to see it. Each of the 344 rows is a penguin, with its species, its island and its measurements.

## 2. Remove incomplete rows

A few penguins were not measured.

1. Back on the **Pipeline** tab, right-click and choose **New Node ▸ Transformer**.
2. Set **Micro type** to `drop_na`.
3. Drag from the circle on the right of the first node to the circle on the left of the new one. They are now wired.
4. In **columns**, choose `bill_length_mm`, then `bill_depth_mm`.

In the Table tab, this step has 342 rows: two penguins had no bill measurements.

## 3. Draw it

1. Add **New Node ▸ Grapher** and set **Micro type** to `matplotlib_plot`.
2. Wire the `drop_na` node into it.
3. Set **x** to `bill_length_mm` and **y** to `bill_depth_mm`.
4. Set **color by** to `species`.

A small preview appears under the node. Click it to see the chart full size.

## What you see

Three clouds, one per species. Adelie penguins have short, deep bills; Gentoo have long, shallow ones; Chinstrap have long, deep ones. So yes, the bill nearly gives the species away.

Now clear **color by**. The clouds merge, and longer bills seem to go with *shallower* ones. Within each species, the opposite is true. Colouring by group often changes the story.

## 4. Keep it

- **The chart:** right-click the node and choose **Add to Dashboard**. Your chart is now on the **Dashboard** tab, ready for a title.
- **The pipeline:** press Cmd+S (Ctrl+S on Windows and Linux).

## Try next

- Set **x** to `flipper_length_mm` and **y** to `body_mass_g`.
- Double-click the name of a node to give it a clearer one.

Finished file: [1_first_chart.json](../../../examples/tutorials/1_first_chart.json) · **Next:** [Clean a real file](2-clean-a-file.md)
