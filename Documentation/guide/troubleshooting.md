# Troubleshooting

When a step fails, its dot turns red and the [Problems panel](../panels/problems.md) says why. Start there. Unsure what a setting does? Select the node and open the **Documentation** tab beside it. This page covers the usual suspects.

## Loading

### My CSV file opens as a single column

The file uses another separator. Set `sep` to `;` in [`csv_loader`](../nodes/loading.md#csv_loader). If that changes nothing, try `\t`.

### Accents are garbled

The file uses another encoding. Set `encoding` to `latin-1` or `cp1252` in the loader.

### My numbers are treated as text

Open the Table tab: a column of numbers listed under *String / categorical variables* is text. Usual causes:

- **A decimal comma** (`12,5`): set `decimal` to `,` in the loader.
- **A symbol or a space** (`12 €`): remove it with [`custom_operation`](../nodes/transform.md#custom_operation), then convert the column with [`change_type`](../nodes/transform.md#change_type).

### My dates are in the wrong order

They are still text, so `02/01/2024` sorts before `15/12/2023`. Turn on `parse_dates` in the loader. If days and months are swapped, give the exact [date pattern](../features.md#date-patterns).

## Building

### Nothing happens when I change a setting

Look at the **auto** pill, top right. If it is dimmed, automatic runs are off: click it to turn them on, or press **Run Pipeline**.

### A node stays grey

It is waiting. Either one of its inputs has no wire, or a step before it failed. Point at the dot to see which.

### A column is missing from the list

The list shows the columns of the table coming in. Check that the node is wired, that the step before it is green, and that the column was not removed on the way. Some settings only accept numbers.

### A setting has disappeared

Many settings only appear when another makes them useful. The node pages say so under *Shown when*.

### A node is missing from the menu

Its family may be switched off. See **Toolbox** in [Preferences](../panels/preferences.md#toolbox).

## Charts

### The chart is empty, or has too few points

Rows with a gap in `x` or `y` are not drawn. Then look at the axis limits: fixed limits can leave the data outside the frame. Clear them to go back to automatic.

### My bars show the wrong height

`matplotlib_plot` draws one bar per row. With several rows per category, they cover each other. Total them first with [`group_by`](../nodes/transform.md#group_by).

### Everything is squeezed into a corner

One very large value stretches the axis. Try `log_x` or `log_y`, or remove the value with [`row_filter`](../nodes/transform.md#row_filter) if it is a mistake.

### The text is too small in my report

Make the chart itself smaller, with `fig_width` and `fig_height`. The text then takes up more room in it.

## Models

### The model refuses my columns

Models take numbers only and dislike gaps. Use [`one_hot_encode`](../nodes/transform.md#one_hot_encode) for text columns, and [`drop_na`](../nodes/transform.md#drop_na) or [`fill_na`](../nodes/transform.md#fill_na) for gaps.

### The score is too good to be true

It usually is. Check that you score the *test* rows, and that no column gives the answer away, such as a "date of cancellation" when predicting cancellations.

## Speed

### It is slow after every change

- While building, work on fewer rows with [`sample`](../nodes/transform.md#sample).
- Click the **auto** pill to pause automatic runs, then press **Run Pipeline** when ready.
- `learning_curve_plot`, `auto_arima` and every `optimize` option repeat their work many times. Add them last.

### I want everything recalculated

**File ▸ Force Full Run**. A normal run reuses the steps that have not changed.

## Installing

### macOS says the app is damaged

It is not. See the [installation guide](../../INSTALL.md).

## Still stuck?

Open an issue on [GitHub](https://github.com/Antoine-Merienne/ruyso/issues). Include the message from the Problems panel: click the small arrow on its right, then **Copy**. Issues are public, so leave out private data.
