# 3. Compare two groups

Two averages are never exactly equal. A test helps you tell a real difference from chance.

**The question:** do restaurant customers spend more at dinner than at lunch?

![The finished pipeline](../../images/tutorials/3_compare_groups.png)

## 1. Look first

1. Add a Data Loader, `example_data`, and set **dataset** to `seaborn/tips`. Each of the 244 rows is a bill.
2. Add a Grapher, `box_plot`, and wire it in. Set **category column** to `time` and **value column** to `total_bill`.

The dinner box sits higher, but the two overlap a lot. Is that difference real?

## 2. Pick the right test

Some tests expect bell-shaped data. To check, add a Statistics node, `normality_test`, wire the data in, and set **column** to `total_bill`.

Open the Table tab and look at the result. The p-value is almost 0, so the bills are *not* bell-shaped: most are small, and a few are very large. This is common with money.

## 3. Run the test

Add a Statistics node, `independent_samples_test`, and wire the data in. Set:

- **value column** to `total_bill`
- **group column** to `time`
- **test** to `mann_whitney`, which does not need bell-shaped data

## How to read it

The p-value is about **0.001**. If dinners and lunches were really alike, data this different would turn up about once in a thousand tries. So the difference is very likely real: dinners cost more.

Two things the test does *not* say:

- **How big the difference is.** The box plot shows that.
- **Why.** Perhaps dinner is dearer, or perhaps larger groups come in the evening.

## Try next

- Compare `tip` instead of `total_bill`.
- Compare the four days: set **group column** to `day` and **test** to `kruskal`, which accepts more than two groups.

Finished file: [3_compare_groups.json](../../../examples/tutorials/3_compare_groups.json) · **Next:** [Predict a category](4-predict.md)
