# Grapher nodes

A Grapher (purple) turns a table or a model into a chart. A preview appears under the node and follows every change you make. Click it to open the chart in a window of its own.

**Which one?**

| I want to show… | Node |
|---|---|
| how two numbers relate | [`matplotlib_plot`](#matplotlib_plot), [`regression_plot`](#regression_plot) |
| how one number is spread out | [`histogram_plot`](#histogram_plot) |
| how groups compare | [`box_plot`](#box_plot) |
| totals or averages per category | [`group_by`](transform.md#group_by), then [`matplotlib_plot`](#matplotlib_plot) with `kind` set to `bar` |
| shares of a whole | [`pie_chart`](#pie_chart) |
| how something changes over time | [`time_series_plot`](#time_series_plot) |
| a forecast | [`forecast_plot`](#forecast_plot) |
| whether my model is any good | [`confusion_matrix_plot`](#confusion_matrix_plot), [`roc_curve_plot`](#roc_curve_plot) |
| something on a map | [`geo_plot`](#geo_plot) |

To keep a chart, wire it into [`export_figure`](export.md#export_figure), or right-click the node and choose **Add to Dashboard**.

<!-- gen: index -->
**[Tables as pictures](#tables-as-pictures)**

| Node | In one line |
|---|---|
| [`table_viewer`](#table_viewer) | Turns a small table into a picture, for a report or a slide. |

**[Everyday charts](#everyday-charts)**

| Node | In one line |
|---|---|
| [`matplotlib_plot`](#matplotlib_plot) | The all-purpose chart: points, lines or bars from two columns. |
| [`regression_plot`](#regression_plot) | Draws the trend between two numbers, with a band showing how sure it is. |
| [`box_plot`](#box_plot) | Compares how a number is spread across groups. |
| [`histogram_plot`](#histogram_plot) | Shows how the values of one column are spread out. |
| [`heatmap_plot`](#heatmap_plot) | Crosses two text columns in a coloured grid. |
| [`pie_chart`](#pie_chart) | Shows the share of each category. |
| [`heatmap_1d`](#heatmap_1d) | Shows one column as a strip of coloured cells. |
| [`density_2d`](#density_2d) | Shows where points pile up, when there are too many to tell apart. |
| [`autocorrelogram`](#autocorrelogram) | Shows how much a series depends on its own past. |

**[Time](#time)**

| Node | In one line |
|---|---|
| [`time_series_plot`](#time_series_plot) | Shows one number over time. |
| [`multivariate_timeseries_plot`](#multivariate_timeseries_plot) | Shows several series over the same period. |
| [`forecast_plot`](#forecast_plot) | Shows the past of a series and its forecast. |
| [`var_acorr_plot`](#var_acorr_plot) | Checks that a `var` model has not left a pattern behind. |
| [`irf_plot`](#irf_plot) | Shows how a shock to one series spreads to the others over time. |

**[Checking a model that predicts categories](#checking-a-model-that-predicts-categories)**

| Node | In one line |
|---|---|
| [`confusion_matrix_plot`](#confusion_matrix_plot) | Shows which categories the model mixes up. |
| [`roc_curve_plot`](#roc_curve_plot) | Shows how well the model separates two categories, at every level of caution. |
| [`precision_recall_plot`](#precision_recall_plot) | Shows the trade-off between finding every case and raising false alarms. |
| [`det_curve_plot`](#det_curve_plot) | Shows the two kinds of mistake against each other. |
| [`calibration_curve_plot`](#calibration_curve_plot) | Shows whether the model's probabilities can be trusted. |
| [`learning_curve_plot`](#learning_curve_plot) | Shows whether more data would help. Works for both kinds of model. |

**[Checking a model that predicts numbers](#checking-a-model-that-predicts-numbers)**

| Node | In one line |
|---|---|
| [`qq_plot`](#qq_plot) | Checks whether a model's errors are bell-shaped. |

**[Summarising columns](#summarising-columns)**

| Node | In one line |
|---|---|
| [`pca_scree_plot`](#pca_scree_plot) | Shows how much each component of a `pca` keeps. |
| [`pca_corr_circle`](#pca_corr_circle) | Shows what the components of a `pca` are made of. |

**[Maps](#maps)**

| Node | In one line |
|---|---|
| [`geo_plot`](#geo_plot) | Draws a map, coloured or sized by a column. |
| [`geo_density`](#geo_density) | Shows where points are concentrated on a map. |
<!-- /gen -->

## Tables as pictures

### `table_viewer`

Turns a small table into a picture, for a report or a slide.

![Example of table_viewer](../images/nodes/table_viewer.png)

Meant for a few rows. To browse a whole table, use the [Table tab](../panels/table.md). The `three_line` style suits academic work.

<!-- gen: node table_viewer -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `decimals` | `2` | How many decimals to show. |
| `max_rows` | `30` | Most rows to show. The picture says when some are left out. |
| `max_cols` | `12` | Most columns to show. |
| `show_index` | off | Show the row labels. |
| `font_size` | `9` | Size of the text. |
| `style` | `shaded` | `shaded`: coloured header and alternating rows. `three_line`: the style of scientific journals. `grid`: every border. `striped`: alternating rows. `minimal`: a line under the header. |
| `header_color` | `#cfe2f3` | Colour of the header. *Shown when `style` is `shaded`.* |
| `row_height` | `1.5` | Height of the rows. |
| `padding` | `0.08` | Empty margin around the table. |

Plus 6 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Everyday charts

### `matplotlib_plot`

The all-purpose chart: points, lines or bars from two columns.

![Example of matplotlib_plot](../images/nodes/matplotlib_plot.png)

Choose `x` and `y`, then bring in a third column with `color_by`. A text column gives one colour per value; a numeric one gives a colour scale. Shape, size and transparency work the same way with `shape_by`, `size_by` and `alpha_by`, so one chart can show up to six columns. Two or three are usually enough.

**Bars need one row per category.** With several rows each, the bars are drawn on top of each other and you only see the tallest. Either total the table first with [`group_by`](transform.md#group_by), or set `bar_error`, which draws the average of each category and its uncertainty.

<!-- gen: node matplotlib_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 28 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x` | *you choose* | The column along the bottom. |
| `y` | *you choose* | The column up the side. |
| `kind` | `scatter` | `scatter` draws points, `line` joins them, `bar` draws bars. |
| `color_by` | *blank* | Give each value of this column its own colour. |
| `mark_color` | `darkblue` | The colour, when `color_by` is blank. *Shown when `color_by` is blank.* |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `bar_mode` | `dodge` | Place coloured bars side by side (`dodge`), on top of each other (`stack`) or overlapping (`layer`). *Shown when `kind` is `bar` and `color_by` is filled in.* |
| `bar_error` | `none` | Draw the average of each category, with an error bar: `sem` (standard error), `std` (spread), `ci_95` or `ci_99` (confidence interval). Choices: `none`, `sem`, `std`, `ci_95`, `ci_99`. *Shown when `kind` is `bar`.* |
| `line_fill` | off | Fill the area under the line. *Shown when `kind` is `line`.* |
| `line_stack` | off | Pile the coloured lines on top of each other. *Shown when `kind` is `line` and `color_by` is filled in.* |
| `shape_by` | *blank* | Give each value of this column its own point shape, line style or bar pattern. |
| `marker_shape` | `circle` | Shape of the points. Choices: `circle`, `square`, `triangle`, `diamond`, `plus`, `cross`, `star`, `point`. *Shown when `kind` is `scatter` and `shape_by` is blank.* |
| `line_style` | `solid` | Style of the line. Choices: `solid`, `dashed`, `dash-dot`, `dotted`. *Shown when `kind` is `line` and `shape_by` is blank.* |
| `bar_hatch` | `none` | Pattern inside the bars. Choices: `none`, `diagonal`, `back-diagonal`, `cross`, `dots`, `stars`. *Shown when `kind` is `bar` and `shape_by` is blank.* |
| `shape_map` | `assorted` | Which series of shapes to hand out. Choices: `assorted`, `geometric`, `bold`, `minimal`. *Shown when `shape_by` is a text or yes/no column.* |
| `size_by` | *blank* | Make marks larger or thicker according to this column. |
| `point_size` | `18` | Size of the points. *Shown when `kind` is `scatter` and `size_by` is blank.* |
| `line_width` | `1.2` | Thickness of the line. *Shown when `kind` is `line` and `size_by` is blank.* |
| `size_min` | `10` | Point size for the smallest value. *Shown when `kind` is `scatter` and `size_by` is filled in.* |
| `size_max` | `200` | Point size for the largest value. *Shown when `kind` is `scatter` and `size_by` is filled in.* |
| `width_min` | `0.6` | Line thickness for the smallest value. *Shown when `kind` is `line` and `size_by` is filled in.* |
| `width_max` | `4` | Line thickness for the largest value. *Shown when `kind` is `line` and `size_by` is filled in.* |
| `alpha_by` | *blank* | Make marks more or less see-through according to this column. |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. *Shown when `alpha_by` is blank.* |
| `alpha_min` | `0.25` | Opacity for the smallest value. *Shown when `alpha_by` is filled in.* |
| `alpha_max` | `1` | Opacity for the largest value. *Shown when `alpha_by` is filled in.* |
| `show_marginals` | off | Add a small distribution along the top and right edges. *Shown when `kind` is `scatter`.* |
| `marginal_kind` | `histogram` | How those distributions are drawn. Choices: `histogram`, `kde`, `histogram+kde`, `rug`. *Shown when `show_marginals` is on.* |

Plus 21 [shared chart settings](#settings-every-chart-shares): `title`, `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `regression_plot`

Draws the trend between two numbers, with a band showing how sure it is.

![Example of regression_plot](../images/nodes/regression_plot.png)

`lowess` follows whatever shape the data has, and `linear` forces a straight line. With `color_by`, you get one trend per group, which often tells a different story from the overall trend. Where the band is wide, there is little data to rely on.

<!-- gen: node regression_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 19 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x` | *you choose* | The column along the bottom. |
| `y` | *you choose* | The numeric column up the side. |
| `method` | `lowess` | `lowess` follows the data's curve; `linear` draws a straight line. |
| `frac` | `0.667` | Share of the data each part of the curve looks at. Higher is smoother. *Shown when `method` is `lowess`.* |
| `show_points` | off | Also draw the individual points. |
| `ci_style` | `band` | How the uncertainty is drawn: a shaded `band`, dashed `lines`, an `errorbar` per point, or `none`. |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. *Shown when `ci_style` is not `none`.* |
| `n_boot` | `200` | How many redraws are used to find the uncertainty band. More is slower. *Shown when `method` is `lowess` and `ci_style` is not `none`.* |
| `color_by` | *blank* | Draw one curve per value of this column, each in its own colour. |
| `mark_color` | `darkblue` | The colour, when `color_by` is blank. *Shown when `color_by` is blank.* |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `shape_by` | *blank* | Draw one curve per value of this column, each with its own line style. |
| `line_style` | `solid` | Style of the line. Choices: `solid`, `dashed`, `dash-dot`, `dotted`. *Shown when `shape_by` is blank.* |
| `marker_shape` | `circle` | Shape of the points. Choices: `circle`, `square`, `triangle`, `diamond`, `plus`, `cross`, `star`, `point`. *Shown when `show_points` is on and `shape_by` is blank.* |
| `shape_map` | `assorted` | Which series of shapes to hand out. Choices: `assorted`, `geometric`, `bold`, `minimal`. *Shown when `shape_by` is a text or yes/no column.* |
| `line_width` | `2` | Thickness of the line. |
| `point_size` | `28` | Size of the points. *Shown when `show_points` is on.* |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `point_alpha` | `0.55` | See-through level of the points. *Shown when `show_points` is on.* |

Plus 21 [shared chart settings](#settings-every-chart-shares): `title`, `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `box_plot`

Compares how a number is spread across groups.

![Example of box_plot](../images/nodes/box_plot.png)

The line inside the box is the median: half the values are below it. The box holds the middle half of the data. Dots beyond the lines are unusual values, not necessarily errors. With little data, `kind` set to `swarm` shows every point and is more honest.

<!-- gen: node box_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 14 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `category_column` | *you choose* | The column that defines the groups. |
| `value_column` | *you choose* | The numeric column to compare. |
| `kind` | `box` | `box` shows the median and quarters, `violin` the full shape, `boxen` more detail for large data, `swarm` every point. |
| `orientation` | `vertical` | Upright or lying boxes. Choices: `vertical`, `horizontal`. |
| `point_size` | `4` | Size of the points. *Shown when `kind` is `swarm`.* |
| `swarm_max_points` | `2000` | Above this many rows, a random part is drawn and the chart says so. *Shown when `kind` is `swarm`.* |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `show_outliers` | on | Show unusually far points one by one. *Shown when `kind` is `box` or `boxen`.* |
| `box_stat` | `iqr` | What the box covers: the middle half of the data (`iqr`), the average plus or minus the spread (`std_dev`), or the uncertainty of the average (`ci`). *Shown when `kind` is `box`.* |
| `std_k` | `1` | How many standard deviations the box covers. *Shown when `box_stat` is `std_dev`.* |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. *Shown when `box_stat` is `ci`.* |
| `color_by` | *blank* | Give each value of this column its own colour. |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `single_color` | `darkblue` | The colour, when `color_by` is blank. *Shown when `color_by` is ``.* |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `histogram_plot`

Shows how the values of one column are spread out.

![Example of histogram_plot](../images/nodes/histogram_plot.png)

Look for where most values sit, whether there are two humps (often two groups mixed together), and values far from the rest. Change `bins` a few times before drawing a conclusion.

<!-- gen: node histogram_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `value_column` | *you choose* | The numeric column to show. |
| `mode` | `histogram` | Bars (`histogram`), a smooth curve (`kde`) or `both`. |
| `bins` | `30` | How many bars. Try a few values: too few hides the shape, too many makes it noisy. *Shown when `mode` is not `kde`.* |
| `stat` | `count` | What bar heights mean: the number of rows (`count`), the share of rows (`probability`), or a scale where total area is 1 (`density`). *Shown when `mode` is not `kde`.* |
| `color_by` | *blank* | Give each value of this column its own colour. |
| `multiple` | `layer` | Overlap the groups (`layer`), pile them up (`stack`) or place them side by side (`dodge`). *Shown when `color_by` is filled in.* |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `single_color` | `darkblue` | The colour, when `color_by` is blank. *Shown when `color_by` is ``.* |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `heatmap_plot`

Crosses two text columns in a coloured grid.

![Example of heatmap_plot](../images/nodes/heatmap_plot.png)

Counts by default. Use `row_percent` to compare rows of different sizes, or `aggregate` to show, say, the average price in each cell. With `association`, strong colours mark combinations that are more or less common than chance would give.

<!-- gen: node heatmap_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 7 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x_column` | *you choose* | The text column across the top. |
| `y_column` | *you choose* | The text column down the side. |
| `statistic` | `count` | What each cell shows: how many rows (`count`), their share of the row or column (`row_percent`, `column_percent`), a summary of a number (`aggregate`), or how far from chance the combination is (`association`). |
| `value_column` | *blank* | The number to summarise. *Shown when `statistic` is `aggregate`.* |
| `aggregate` | `mean` | How to summarise it. Choices: `mean`, `median`, `sum`, `count`, `min`, `max`. *Shown when `statistic` is `aggregate`.* |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). |
| `annotate` | on | Write the number in each cell. |

Plus 9 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `axis_font_size`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `pie_chart`

Shows the share of each category.

![Example of pie_chart](../images/nodes/pie_chart.png)

Keep it to five slices or fewer; `top_n` groups the small ones. When shares are close, bars or the `tile` style are easier to compare.

<!-- gen: node pie_chart -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 7 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The text column to count. |
| `style` | `pie` | A `pie`, a `doughnut`, or a grid of squares (`tile`), which is easier to compare by eye. |
| `top_n` | `0` | Show only the largest categories and group the rest as other. `0` shows them all. |
| `show_percent` | on | Write the percentages. *Shown when `style` is not `tile`.* |
| `doughnut_width` | `0.4` | Thickness of the ring. *Shown when `style` is `doughnut`.* |
| `tile_columns` | `10` | How many squares per row. *Shown when `style` is `tile`.* |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). |

Plus 9 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_location` (`outside right`), `legend_font_size`.

</details>
<!-- /gen -->

### `heatmap_1d`

Shows one column as a strip of coloured cells.

![Example of heatmap_1d](../images/nodes/heatmap_1d.png)

With `columns_per_row` set to 7 (days) or 12 (months), it becomes a calendar that makes patterns and odd days stand out. The example has one row per year and one cell per month.

<!-- gen: node heatmap_1d -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The numeric column to use. |
| `label_column` | *blank* | A column whose values label the cells. Used when the strip is a single row. |
| `orientation` | `horizontal` | Lay the strip across or down. Choices: `horizontal`, `vertical`. |
| `columns_per_row` | `0` | Wrap into rows of this many cells: `7` turns days into a calendar. `0` keeps one strip. |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). |
| `show_colorbar` | on | Show the colour scale. |
| `show_values` | off | Write the number in each cell. |
| `decimals` | `2` | How many decimals to show. *Shown when `show_values` is on.* |

Plus 6 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6`), `fig_height` (`2.2`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `density_2d`

Shows where points pile up, when there are too many to tell apart.

![Example of density_2d](../images/nodes/density_2d.png)

A scatter chart of 50,000 points is a blob. This shows the hills instead. Use `hexbin` for very large tables.

<!-- gen: node density_2d -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 11 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x` | *you choose* | The numeric column along the bottom. |
| `y` | *you choose* | The numeric column up the side. |
| `kind` | `contour` | Smooth `contour` lines, or `hexbin` hexagons, better with many rows. |
| `color_by` | *blank* | Draw one set of contours per value of this column. *Shown when `kind` is `contour`.* |
| `fill` | on | Colour between the contour lines. *Shown when `kind` is `contour`.* |
| `levels` | `10` | How many contour steps. *Shown when `kind` is `contour`.* |
| `gridsize` | `30` | How many hexagons across. More shows finer detail. *Shown when `kind` is `hexbin`.* |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). |
| `show_points` | off | Also draw the individual points. |
| `show_marginals` | off | Add a small distribution along the top and right edges. |
| `marginal_kind` | `histogram` | How those distributions are drawn. Choices: `histogram`, `kde`, `histogram+kde`, `rug`. *Shown when `show_marginals` is on.* |

Plus 20 [shared chart settings](#settings-every-chart-shares): `show_legend`, `legend_location` (`best`), `legend_font_size`, `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`4.5`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `autocorrelogram`

Shows how much a series depends on its own past.

![Example of autocorrelogram](../images/nodes/autocorrelogram.png)

Each bar is the link with the value that many steps back. Bars inside the shaded zone mean nothing. Regular peaks, such as every 12 bars, reveal a repeating pattern. A very slow decline means the series has a trend to remove with [`diff`](transform.md#diff).

<!-- gen: node autocorrelogram -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 7 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The series, with rows already in time order. |
| `show_acf` | on | Show the overall link with earlier values (ACF). |
| `show_pacf` | on | Show the direct link only (PACF). |
| `max_lag` | `20` | How many steps back to show. |
| `show_ci` | on | Shade the zone where a bar is too small to mean anything. |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. *Shown when `show_ci` is on.* |
| `pacf_method` | `ywm` | Advanced: how the PACF is calculated. Choices: `ywm`, `ywadjusted`, `ols`, `ld`. *Shown when `show_pacf` is on.* |

Plus 6 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Time

### `time_series_plot`

Shows one number over time.

![Example of time_series_plot](../images/nodes/time_series_plot.png)

The date column must hold real dates; if the axis looks wrong, see [Dates in text files](loading.md#dates-in-text-files). `x_tick_freq` only changes the labels. To get monthly values, use [`resample_datetime`](transform.md#resample_datetime).

<!-- gen: node time_series_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 14 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x_column` | *you choose* | The date column. |
| `y_column` | *you choose* | The numeric column to follow. |
| `mark` | `line` | How values are drawn. Choices: `line`, `line+markers`, `markers`, `bars`. |
| `x_tick_freq` | `auto` | Spacing of the dates written on the axis. Changes the labels, not the data. Choices: `auto`, `year`, `quarter`, `month`, `week`, `day`, `hour`. |
| `color_by` | *blank* | Draw one series per value of this column, each in its own colour. |
| `style_by` | *blank* | Draw one series per value of this column, each with its own style. With `color_by`, use the same column. |
| `multiple` | `layer` | Overlap the series (`layer`), pile them up (`stack`) or place bars side by side (`dodge`). |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `single_color` | `darkblue` | The colour, when `color_by` is blank. *Shown when `color_by` is ``.* |
| `shape_map` | `assorted` | Which series of shapes to hand out. Choices: `assorted`, `geometric`, `bold`, `minimal`. *Shown when `style_by` is filled in.* |
| `marker_shape` | `circle` | Shape of the points. Choices: `circle`, `square`, `triangle`, `diamond`, `plus`, `cross`, `star`, `point`. *Shown when `mark` is `markers` or `line+markers` and `style_by` is blank.* |
| `line_style` | `solid` | Style of the line. Choices: `solid`, `dashed`, `dash-dot`, `dotted`. *Shown when `mark` is `line` or `line+markers` and `style_by` is blank.* |
| `bar_hatch` | `none` | Pattern inside the bars. Choices: `none`, `diagonal`, `back-diagonal`, `cross`, `dots`, `stars`. *Shown when `mark` is `bars` and `style_by` is blank.* |

Plus 20 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `multivariate_timeseries_plot`

Shows several series over the same period.

![Example of multivariate_timeseries_plot](../images/nodes/multivariate_timeseries_plot.png)

If one series is in thousands and another in units, use the `grid` layout, or turn on `normalize`.

<!-- gen: node multivariate_timeseries_plot -->
**Takes** `df` (table) · **Gives** `figure` (chart)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `datetime_column` | *you choose* | The date column. |
| `variables` | *blank* | The series to draw. |
| `layout` | `overlay` | All on one chart (`overlay`) or one panel each (`grid`). |
| `normalize` | off | Put every series on the same scale, to compare shapes rather than sizes. |
| `x_tick_freq` | `auto` | Spacing of the dates written on the axis. Changes the labels, not the data. Choices: `auto`, `year`, `quarter`, `month`, `week`, `day`, `hour`. |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `colormap` | `tab10` | The set of colours. See [colours](#colours). *Shown when `layout` is `overlay`.* |
| `mark_color` | `materialblue` | Colour of the lines. *Shown when `layout` is `grid`.* |

Plus 20 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_y`, `fig_width` (`6.5`), `fig_height` (`4.5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `forecast_plot`

Shows the past of a series and its forecast.

![Example of forecast_plot](../images/nodes/forecast_plot.png)

Wire in the `model` output of [`arima`](statistics.md#arima), [`auto_arima`](statistics.md#auto_arima) or [`var`](statistics.md#var). How far it looks ahead is set on that node, with `forecast_periods`. The band widens because the further ahead, the less sure the forecast.

<!-- gen: node forecast_plot -->
**Takes** `model` (fitted model) · **Gives** `figure` (chart)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `variables` | *blank* | The series to draw. With none ticked, all of them. |
| `confidence_level` | `0.95` | How sure the interval should be. For ARIMA models, set it on the model node instead. |
| `history_window` | `0` | How many past points to show. `0` shows them all. |
| `history_color` | `darkblue` | Colour of the past. |
| `forecast_color` | `#d1495b` | Colour of the forecast. |
| `ci_style` | `band` | How the uncertainty is drawn: a shaded `band`, dashed `lines`, an `errorbar` per point, or `none`. |

Plus 9 [shared chart settings](#settings-every-chart-shares): `axis_font_size`, `show_grid` (on), `log_y`, `fig_width` (`6.5`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `var_acorr_plot`

Checks that a `var` model has not left a pattern behind.

![Example of var_acorr_plot](../images/nodes/var_acorr_plot.png)

Bars that stay small after the first one are good news. Tall ones suggest raising `lags`.

<!-- gen: node var_acorr_plot -->
**Takes** `model` (fitted model) · **Gives** `figure` (chart)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `max_lag` | `12` | How many steps back to show. |
| `confidence_level` | `0.95` | Level of the band inside which bars mean nothing. |

Plus 6 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6.5`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `irf_plot`

Shows how a shock to one series spreads to the others over time.

![Example of irf_plot](../images/nodes/irf_plot.png)

Each column is the series being shaken, each row one that reacts. If the band contains 0, the effect may not be real.

<!-- gen: node irf_plot -->
**Takes** `model` (fitted model) · **Gives** `figure` (chart)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `periods` | `10` | How many steps to follow after the shock. |
| `orthogonalized` | on | Separate shocks that tend to happen together. Leave on for most uses. |
| `cumulative` | off | Add the effects up over time. |
| `responses` | *blank* | The series that react, one row each. With none ticked, all. |
| `shocks` | *blank* | The series that are shaken, one column each. With none ticked, all. |
| `line_color` | `darkblue` | Colour of the line. |
| `ci_style` | `band` | How the uncertainty is drawn: a shaded `band`, dashed `lines`, an `errorbar` per point, or `none`. |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. |

Plus 6 [shared chart settings](#settings-every-chart-shares): `fig_width` (`6.5`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Checking a model that predicts categories

Wire the model with `X_test` and `y_test`, never the training rows.

### `confusion_matrix_plot`

Shows which categories the model mixes up.

![Example of confusion_matrix_plot](../images/nodes/confusion_matrix_plot.png)

Rows are the truth, columns the prediction. The diagonal holds the right answers, and everything else is a mistake. In the example, 4 females were called male, and 2 males were called female.

<!-- gen: node confusion_matrix_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `normalize` | `none` | Show counts (`none`) or shares: of each real category (`true`), of each predicted one (`pred`), or of everything (`all`). |
| `colormap` | `Blues` | The set of colours. See [colours](#colours). |
| `annotate` | on | Write the number in each cell. |
| `colorbar` | on | Show the colour scale. |

Plus 11 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `axis_font_size`, `show_grid` (off), `show_box`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `roc_curve_plot`

Shows how well the model separates two categories, at every level of caution.

![Example of roc_curve_plot](../images/nodes/roc_curve_plot.png)

The closer the curve hugs the top-left corner, the better. The dashed diagonal is pure guessing. `AUC` sums it up: 0.5 is guessing, 1 is perfect.

<!-- gen: node roc_curve_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `show_chance_level` | on | Draw the line a random guess would give. |
| `line_color` | `darkblue` | Colour of the curve, with two categories. |
| `colormap` | `tab10` | Colours of the curves, with three categories or more. |
| `line_width` | `1.6` | Thickness of the line. |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `precision_recall_plot`

Shows the trade-off between finding every case and raising false alarms.

![Example of precision_recall_plot](../images/nodes/precision_recall_plot.png)

More telling than the ROC curve when one category is rare, such as fraud. The higher and further right, the better.

<!-- gen: node precision_recall_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `show_chance_level` | on | Draw the line a random guess would give. |
| `line_color` | `darkblue` | Colour of the curve, with two categories. |
| `colormap` | `tab10` | Colours of the curves, with three categories or more. |
| `line_width` | `1.6` | Thickness of the line. |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `det_curve_plot`

Shows the two kinds of mistake against each other.

![Example of det_curve_plot](../images/nodes/det_curve_plot.png)

False alarms along the bottom, missed cases up the side. The closer to the bottom-left corner, the better.

<!-- gen: node det_curve_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `show_chance_level` | on | Draw the line a random guess would give. |
| `line_color` | `darkblue` | Colour of the curve, with two categories. |
| `colormap` | `tab10` | Colours of the curves, with three categories or more. |
| `line_width` | `1.6` | Thickness of the line. |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `calibration_curve_plot`

Shows whether the model's probabilities can be trusted.

![Example of calibration_curve_plot](../images/nodes/calibration_curve_plot.png)

When the model says 70%, is it right 70% of the time? On the dotted line, yes. Below it, the model is too confident. Works with two categories only.

<!-- gen: node calibration_curve_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `n_bins` | `10` | How many points on the curve. Use fewer with little data. |
| `strategy` | `uniform` | Cut the probabilities into equal ranges (`uniform`) or into groups of equal size (`quantile`). |
| `show_reference_line` | on | Draw the line a perfect result would follow. |
| `line_color` | `darkblue` | Colour of the line. |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

### `learning_curve_plot`

Shows whether more data would help. Works for both kinds of model.

![Example of learning_curve_plot](../images/nodes/learning_curve_plot.png)

If the two curves are still getting closer, more rows should help. If they have met at a poor score, try other columns or another model. If they stay far apart, the model is memorising. The model is trained many times, so this one is slow.

<!-- gen: node learning_curve_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `cv` | `5` | How many ways the data is split to check each score. |
| `n_points` | `5` | How many training sizes to try. |
| `scoring` | *blank* | The score to use, by its scikit-learn name, such as `accuracy` or `r2`. Blank uses the model's own. |
| `shade_std` | on | Show the spread as a band. Off shows error bars. |
| `train_color` | `darkorange` | Colour of the training score. |
| `test_color` | `darkblue` | Colour of the validation score. |

Plus 21 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_x`, `log_y`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`, `show_legend`, `legend_title`, `legend_location` (`best`), `legend_font_size`.

</details>
<!-- /gen -->

## Checking a model that predicts numbers

### `qq_plot`

Checks whether a model's errors are bell-shaped.

![Example of qq_plot](../images/nodes/qq_plot.png)

Points close to the line are fine. Points that bend away at the ends mean the model makes more large errors than expected.

<!-- gen: node qq_plot -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put the errors on a common scale first. |
| `point_size` | `18` | Size of the points. |
| `point_color` | `darkblue` | Colour of the points. |
| `show_reference_line` | on | Draw the line a perfect result would follow. |

Plus 15 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `fig_width` (`6`), `fig_height` (`5`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Summarising columns

### `pca_scree_plot`

Shows how much each component of a `pca` keeps.

![Example of pca_scree_plot](../images/nodes/pca_scree_plot.png)

Wire in the `variance` output of [`pca`](statistics.md#pca). Keep the components before the bars level off.

<!-- gen: node pca_scree_plot -->
**Takes** `variance` (table) · **Gives** `figure` (chart)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `show_cumulative` | on | Add a line showing the running total. |
| `show_kaiser_line` | off | Draw a common cut-off: components above it carry more than one original column's worth. |
| `bar_color` | `darkblue` | Colour of the bars. |
| `line_color` | `crimson` | Colour of the running total. *Shown when `show_cumulative` is on.* |

Plus 16 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `x_min`, `x_max`, `y_min`, `y_max`, `axis_font_size`, `show_grid` (on), `show_box`, `log_y`, `fig_width` (`6`), `fig_height` (`4`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `pca_corr_circle`

Shows what the components of a `pca` are made of.

![Example of pca_corr_circle](../images/nodes/pca_corr_circle.png)

Wire in both `loadings` and `variance`. Arrows pointing the same way are columns that rise together; opposite arrows move in opposite directions. Short arrows are poorly shown by these two components.

<!-- gen: node pca_corr_circle -->
**Takes** `loadings` (table), `variance` (table) · **Gives** `figure` (chart)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `x_component` | `PC1` | The component along the bottom. |
| `y_component` | `PC2` | The component up the side. |
| `show_circle` | on | Draw the circle no arrow can leave. |
| `arrow_color` | `darkblue` | Colour of the arrows. |
| `label_font_size` | `9` | Size of the names on the arrows. |

Plus 11 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `axis_font_size`, `show_grid` (on), `show_box`, `fig_width` (`6`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Maps

### `geo_plot`

Draws a map, coloured or sized by a column.

![Example of geo_plot](../images/nodes/geo_plot.png)

Colour areas by a number, or size points by one. `overlay` takes a second layer drawn on top, such as borders. With very uneven numbers, `quantiles` shows more contrast than `continuous`. If the shapes look squashed, convert them with [`reproject`](transform.md#reproject) first.

<!-- gen: node geo_plot -->
**Takes** `gdf` (map table), `overlay` (map table, optional) · **Gives** `figure` (chart)

<details>
<summary>All 20 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `color_by` | *blank* | Give each value of this column its own colour. |
| `classification` | `continuous` | How a number becomes colours: a smooth scale (`continuous`), groups of equal size (`quantiles`), equal steps (`equal_interval`), natural gaps (`natural_breaks`) or distance from the average (`std_mean`). *Shown when `color_by` is filled in.* |
| `classes` | `5` | How many colour groups. Not used by `continuous`. *Shown when `color_by` is filled in.* |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). *Shown when `color_by` is filled in.* |
| `missing_color` | `lightgrey` | Colour of areas with no data. *Shown when `color_by` is filled in.* |
| `single_color` | `#4c78a8` | The colour, when `color_by` is blank. *Shown when `color_by` is ``.* |
| `edge_color` | `white` | Colour of the borders. |
| `line_width` | `0.4` | Thickness of the borders. |
| `size_by` | *blank* | Make points larger according to this column. |
| `markersize` | `12` | Size of the points. *Shown when `size_by` is ``.* |
| `size_min` | `5` | Point size for the smallest value. *Shown when `size_by` is filled in.* |
| `size_max` | `120` | Point size for the largest value. *Shown when `size_by` is filled in.* |
| `alpha` | `0.9` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `legend` | on | Show the legend or the colour scale. |
| `legend_label` | *blank* | Text beside the legend. |
| `overlay_fill` | off | Fill the second layer. Off draws only its outline. |
| `overlay_color` | `black` | Colour of the second layer. |
| `overlay_line_width` | `0.8` | Thickness of the second layer's lines. |
| `show_axes` | off | Show the coordinates around the map. |
| `equal_aspect` | on | Keep the map's proportions. Leave on. |

Plus 10 [shared chart settings](#settings-every-chart-shares): `legend_location` (`best`), `x_label`, `y_label`, `axis_font_size`, `fig_width` (`6`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

### `geo_density`

Shows where points are concentrated on a map.

![Example of geo_density](../images/nodes/geo_density.png)

Wire an outline, such as a country, into `boundary` to give the eye a reference. The example uses invented points.

<!-- gen: node geo_density -->
**Takes** `gdf` (map table), `boundary` (map table, optional) · **Gives** `figure` (chart)

<details>
<summary>All 12 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `kind` | `hexbin` | `hexbin` counts points in hexagons; `kde` draws a smooth surface. |
| `gridsize` | `30` | How many hexagons across. More shows finer detail. *Shown when `kind` is `hexbin`.* |
| `bandwidth` | `0` | Smoothness. `0` chooses for you. *Shown when `kind` is `kde`.* |
| `levels` | `10` | How many contour steps. *Shown when `kind` is `kde`.* |
| `fill` | on | Colour between the contour lines. *Shown when `kind` is `kde`.* |
| `colormap` | `viridis` | The set of colours. See [colours](#colours). |
| `alpha` | `0.85` | See-through level: `1` is solid, `0` invisible. Lower it when points overlap. |
| `show_points` | off | Also draw the individual points. |
| `boundary_color` | `black` | Colour of the outline layer. |
| `boundary_line_width` | `0.8` | Thickness of the outline layer. |
| `show_axes` | off | Show the coordinates around the map. |
| `equal_aspect` | on | Keep the map's proportions. Leave on. |

Plus 9 [shared chart settings](#settings-every-chart-shares): `x_label`, `y_label`, `axis_font_size`, `fig_width` (`6`), `fig_height` (`6`), `title`, `title_font_size`, `title_bold`, `title_italic`.

</details>
<!-- /gen -->

## Settings every chart shares

These appear on most charts. The panel leaves out the ones that make no sense for a given chart.

<!-- gen: group chart -->
| Setting | Default | What it does |
|---|---|---|
| `title` | *blank* | Text above the chart. Blank means no title. |
| `title_font_size` | `12` | Size of the title. |
| `title_bold` | off | Bold title. |
| `title_italic` | off | Italic title. |
| `fig_width` | *varies* | Width of the chart, in inches. |
| `fig_height` | *varies* | Height of the chart, in inches. |
| `axis_font_size` | `10` | Size of the axis names and numbers. |
| `x_label` | *blank* | Name written under the horizontal axis. Blank uses the column name. |
| `y_label` | *blank* | Name written beside the vertical axis. Blank uses the column name. |
| `x_min` | *blank* | Left edge of the horizontal axis. Blank fits the data. Takes a number, or a date such as `2021-03-01`. |
| `x_max` | *blank* | Right edge of the horizontal axis. Blank fits the data. |
| `y_min` | *blank* | Bottom edge of the vertical axis. Blank fits the data. Type `0` to start from zero. |
| `y_max` | *blank* | Top edge of the vertical axis. Blank fits the data. |
| `log_x` | off | Use a logarithmic horizontal axis: each step multiplies instead of adding. Useful when values span from tiny to huge. |
| `log_y` | off | The same, for the vertical axis. |
| `show_grid` | *varies* | Faint lines behind the chart to help read values. |
| `show_box` | *varies* | Draw all four sides of the frame instead of only left and bottom. |
| `show_legend` | on | Show the box explaining what each colour or shape means. |
| `legend_title` | *blank* | Heading of the legend. Blank uses the column name. |
| `legend_location` | *varies* | Where the legend sits. `best` finds the emptiest corner; `outside right` keeps it off the chart. Choices: `best`, `upper right`, `upper left`, `lower right`, `lower left`, `center`, `outside right`. |
| `legend_font_size` | `9` | Size of the legend text. |
<!-- /gen -->

**Axis limits** show the values currently in use, as a starting point. Type over one to fix it, or clear it to let it follow the data again.

## Colours

There are two families of colour sets (*colormaps*), and the list offers the right one for your column:

- **For categories**, such as `tab10`: distinct colours in no particular order.
- **For numbers**, such as `viridis`: a smooth scale from low to high. `viridis` stays readable in black and white, and for most colour-blind readers.

Make your own in **Colormaps ▸ Colormap Designer…**, and choose which ones the lists offer in **Colormaps ▸ Colormap Manager…**.
