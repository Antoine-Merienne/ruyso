# 5. Find hidden groups

This time there is no answer to learn from. You ask the computer to put similar rows together, and see whether the groups mean something.

**The question:** would someone who had never heard of penguin species still find them?

![The finished pipeline](../../images/tutorials/5_find_groups.png)

## 1. Prepare

1. Add a Data Loader, `example_data`, with **dataset** set to `seaborn/penguins`.
2. Add a `drop_na` on `bill_length_mm`, `bill_depth_mm`, `flipper_length_mm` and `body_mass_g`.

## 2. Make the groups

Add a Model, `kmeans_fit`, wire it in, and set **n clusters** to `3`. Each row gets a new `cluster` column: 0, 1 or 2.

The node only looks at numeric columns, so it never sees the species.

The cluster numbers are names, not quantities: group 2 is not twice group 1. Add a Transformer, `change_type`, with **column** set to `cluster` and **target type** to `category`, so that charts treat them as labels.

## 3. Check them

From the `change_type` node, draw two charts:

1. `matplotlib_plot`, with **x** set to `flipper_length_mm`, **y** to `bill_length_mm` and **color by** to `cluster`.
2. `heatmap_plot`, with **x column** set to `cluster` and **y column** to `species`.

## What you see

Look at the heatmap. One group holds all 123 Gentoo penguins and nothing else: a perfect match. The other two are mostly Adelie (127) and mostly Chinstrap (63), with 29 penguins in the wrong one. From measurements alone, the computer nearly found the species.

In real life you have no species column to check against. Compare the groups with what you know, and give them names. If you cannot describe a group in a sentence, it may not mean much.

## Try next

- Set **n clusters** to 2, then 5. The computer always returns the number you ask for, whether or not it makes sense.
- See [choosing the number of groups](../../nodes/model.md#finding-groups).

Finished file: [5_find_groups.json](../../../examples/tutorials/5_find_groups.json) · **Next:** [Forecast a series](6-forecast.md)
