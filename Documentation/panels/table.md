# The Table tab

See your data after every step. This is the best place to check that a step did what you wanted.

![The Table tab](../images/screens/table.png)

## The list of steps (top left)

Each line is a table made by one of your steps. Click one to see it. A step that makes several tables, such as `train_test_split`, has a line for each.

- **Greyed out:** this step has not produced a table yet.
- **· modified:** you changed something since this table was made. Run the pipeline to refresh it.

## The description (bottom left)

| Line | Meaning |
|---|---|
| **Type** | a plain table, one with places, or one with dates |
| **Rows** | number of rows |
| **Variables** | number of columns |
| **Missing / empty** | number of empty cells |

Below, **Numeric variables** gives the average, spread, lowest and highest value of each number or date column. **String / categorical variables** gives how many different values each text column holds.

**A habit worth taking.** After loading a file, check three things:

1. Is the number of rows what you expected?
2. Is a column of numbers listed as text? [Here is why](../guide/troubleshooting.md#my-numbers-are-treated-as-text).
3. Do the lowest and highest values make sense? An age of 999 is usually a code for "unknown".

## The data (right)

The rows themselves. Drag the edge of a column title to widen it.

Only the first 5,000 rows are shown, to stay fast, but your pipeline uses them all. You can change that limit, and the number of decimals, in [Preferences](preferences.md#data).

The table is for reading only. To change values, use a [Transformer](../nodes/transform.md). To open it in Excel, use [`export_table`](../nodes/export.md#export_table).
