# 2. Clean a real file

Real files are messy. This one has semicolons, decimal commas, European dates and gaps. You will turn it into a monthly chart and a summary table.

**The question:** how do a shop's sales change over the year?

![The finished pipeline](../../images/tutorials/2_clean_a_file.png)

## Before you start

Download [shop_sales.csv](../../../examples/tutorials/shop_sales.csv): open the link, then click the download button above the table. The sales are invented. The file starts like this:

```
date;shop;product;units;price
```

## 1. Load the file

1. Add **New Node ▸ Data Loader** and keep `csv_loader`.
2. Click **Browse…** and pick the file. Look at the Table tab: the columns are squashed together, because the file does not separate them with commas.
3. Set **sep** to `;`. The columns appear.
4. Set **decimal** to `,`, so that `4,90` becomes a number.
5. Turn on **parse dates**, set **datetime columns** to `date`, and **datetime format** to `%d/%m/%Y` (day/month/year).

In the Table tab, `date` should now be listed with the numeric variables. That is how you know it holds real dates.

## 2. Fill the gaps

The number of units is missing on some rows. Add a Transformer, `fill_na`, and wire it in. Set **columns** to `units` and **method** to `median`.

The median is a typical value that a few huge orders do not distort. Whenever you fill gaps, remember that you are guessing.

## 3. Calculate the revenue

Add a Transformer, `custom_operation`, and wire it in. In **code**, type:

```python
df['revenue'] = df['units'] * df['price']
```

`df` is the table. The line creates a column called `revenue`. That is all the code you need.

## 4. Total by month

1. Add a `column_filter` and keep `date` and `revenue`.
2. Add a `resample_datetime`. Set **datetime column** to `date`, **rule** to `MS` (one row per month) and **agg** to `sum`.
3. Add a Grapher, `time_series_plot`. Set **x column** to `date`, **y column** to `revenue` and **mark** to `line+markers`.

## 5. Make a summary table

A node can feed several others. Go back to the revenue node and drag a *second* wire from it.

1. Add a `pivot_table`. Set **index** to `product`, **columns** to `shop`, **values** to `revenue` and **functions** to `sum`.
2. Add **New Node ▸ Exporter**, choose `export_table`, and give it a file name. Excel can open the result.

## What you see

- Sales start at about 1,100 in January and peak in October, at about 2,080.
- Coffee earns the most in both shops, and North sells more of it than South. South leads on cocoa and tea.

## Try next

- Change **rule** to `W` for weekly totals. The line gets noisier: less data per point.
- Fill the gaps with `mean` instead, and see whether the totals move.

Finished file: [2_clean_a_file.json](../../../examples/tutorials/2_clean_a_file.json) (after opening it, use **Browse…** to point the first node at your copy of the data) · **Next:** [Compare two groups](3-compare-groups.md)
