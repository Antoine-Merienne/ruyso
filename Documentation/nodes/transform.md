# Transformer nodes

A Transformer (orange) takes a table and gives back a changed copy. The table before it is untouched, so you can always step back. Most real work is here: cleaning, choosing, combining and reshaping.

**Which one?**

| I want to… | Node |
|---|---|
| remove rows with gaps, or fill the gaps | [`drop_na`](#drop_na), [`fill_na`](#fill_na) |
| keep some rows or some columns | [`row_filter`](#row_filter), [`column_filter`](#column_filter) |
| turn text into numbers or dates | [`change_type`](#change_type) |
| get a total or an average per group | [`group_by`](#group_by), [`aggregate`](#aggregate) |
| bring two tables together | [`merge`](#merge), [`concat`](#concat) |
| calculate a new column | [`custom_operation`](#custom_operation) |
| go from daily to monthly figures | [`resample_datetime`](#resample_datetime) |
| prepare data for a model | [`one_hot_encode`](#one_hot_encode), [`scaler`](#scaler), [`train_test_split`](#train_test_split) |

<!-- gen: index -->
**[Everyday steps](#everyday-steps)**

| Node | In one line |
|---|---|
| [`head`](#head) | Keeps the first rows. |
| [`tail`](#tail) | Keeps the last rows. |
| [`sample`](#sample) | Picks rows at random. |
| [`drop_na`](#drop_na) | Removes rows that have empty cells. |
| [`sort`](#sort) | Puts rows in order. |
| [`reset_index`](#reset_index) | Renumbers the rows from 0. |

**[Choosing rows and columns](#choosing-rows-and-columns)**

| Node | In one line |
|---|---|
| [`row_filter`](#row_filter) | Keeps the rows that match a condition. |
| [`column_filter`](#column_filter) | Keeps or removes columns. |
| [`dtype_filter`](#dtype_filter) | Keeps columns of a certain kind, such as all the numbers. |

**[Values and types](#values-and-types)**

| Node | In one line |
|---|---|
| [`change_type`](#change_type) | Converts a column to another type, such as text to a number or a date. |
| [`fill_na`](#fill_na) | Fills empty cells. |
| [`scaler`](#scaler) | Puts numeric columns on the same scale. |
| [`one_hot_encode`](#one_hot_encode) | Turns a text column into one 0/1 column per value. |
| [`ordinal_encode`](#ordinal_encode) | Turns a text column into one column of numbers: 0, 1, 2… |
| [`rename_categories`](#rename_categories) | Renames the values of a text column. |

**[Summarising and reshaping](#summarising-and-reshaping)**

| Node | In one line |
|---|---|
| [`group_by`](#group_by) | Gives one row per group, with every other column summarised the same way. |
| [`aggregate`](#aggregate) | Gives one row per group, with the columns and summaries you choose. |
| [`bin`](#bin) | Cuts a numeric column into ranges. |
| [`concat`](#concat) | Stacks two tables, one under the other or side by side. |
| [`merge`](#merge) | Joins two tables that share a column, such as a customer number. |
| [`pivot`](#pivot) | Spreads one column's values out into several columns. |
| [`unpivot`](#unpivot) | The reverse of `pivot`: stacks several columns into two. |
| [`pivot_table`](#pivot_table) | Makes a summary table, like a pivot table in a spreadsheet. |
| [`train_test_split`](#train_test_split) | Sets some rows aside to test a model honestly. |
| [`covariance_matrix`](#covariance_matrix) | Shows how every pair of numeric columns moves together. |

**[Dates and time](#dates-and-time)**

| Node | In one line |
|---|---|
| [`combine_datetime`](#combine_datetime) | Builds one date column from separate year, month and day columns. |
| [`split_datetime`](#split_datetime) | Breaks a date into year, month, weekday and so on. |
| [`resample_datetime`](#resample_datetime) | Changes the spacing of a time series, for example from daily to monthly. |
| [`diff`](#diff) | Calculates the change from one row to an earlier one. |

**[Maps: preparing](#maps-preparing)**

| Node | In one line |
|---|---|
| [`dataframe_to_geo`](#dataframe_to_geo) | Turns a table with longitude and latitude columns into a map table. |
| [`geo_to_dataframe`](#geo_to_dataframe) | Turns a map table back into an ordinary table. |
| [`reproject`](#reproject) | Converts a map to another coordinate system, moving the coordinates. |
| [`set_crs`](#set_crs) | Says which coordinate system a map already uses, without moving anything. |

**[Maps: combining layers](#maps-combining-layers)**

| Node | In one line |
|---|---|
| [`spatial_join`](#spatial_join) | Adds information from a second layer according to position. |
| [`spatial_filter`](#spatial_filter) | Keeps the shapes that touch, or lie inside, another layer. |
| [`geo_clip`](#geo_clip) | Cuts a layer to the outline of another, like a cookie cutter. |
| [`geo_overlay`](#geo_overlay) | Combines two layers of areas: their overlap, their union or their difference. |

**[Maps: changing shapes](#maps-changing-shapes)**

| Node | In one line |
|---|---|
| [`geo_dissolve`](#geo_dissolve) | Merges the shapes of a group into one. |
| [`geo_explode`](#geo_explode) | Splits a shape made of several parts into one row per part. |
| [`geo_buffer`](#geo_buffer) | Grows every shape by a distance. |
| [`geometry_op`](#geometry_op) | Replaces each shape with a simpler or derived one, such as its centre. |
| [`geo_measures`](#geo_measures) | Adds measurements of each shape as new columns, such as its area. |

**[Your own calculation](#your-own-calculation)**

| Node | In one line |
|---|---|
| [`custom_operation`](#custom_operation) | Runs a few lines of Python of your own on the table. |
<!-- /gen -->

## Everyday steps

### `head`

Keeps the first rows.

Handy for a quick look, or for a top ten after a [`sort`](#sort).

<!-- gen: node head -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `n` | `5` | How many rows to keep. |

</details>
<!-- /gen -->

### `tail`

Keeps the last rows.

With data in time order, this keeps the most recent period.

<!-- gen: node tail -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `n` | `5` | How many rows to keep. |

</details>
<!-- /gen -->

### `sample`

Picks rows at random.

Use it to try things quickly on a large table before running everything. The same `random_state` always picks the same rows.

<!-- gen: node sample -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `mode` | `count` | Draw a fixed number of rows (`count`) or a share of them (`fraction`). |
| `n` | `100` | How many rows to draw. *Shown when `mode` is `count`.* |
| `frac` | `0.1` | Share of the rows to draw. `0.1` is 10%. *Shown when `mode` is `fraction`.* |
| `replace` | off | Allow the same row to be drawn more than once. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `drop_na`

Removes rows that have empty cells.

Tick only the columns you really need. Ticking them all can remove far more rows than expected, so compare the row count before and after in the Table tab.

<!-- gen: node drop_na -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns to check. With none ticked, nothing is removed. |
| `how` | `any` | `any` removes a row when one of the ticked columns is empty; `all` only when they all are. |

</details>
<!-- /gen -->

### `sort`

Puts rows in order.

Time-series nodes expect rows in date order, so sort by date before them. If dates come out in a strange order, they are still text: see [`change_type`](#change_type).

<!-- gen: node sort -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns to sort by. The first ticked counts most. |
| `ascending` | on | Smallest first. Off puts the largest first. |
| `na_position` | `last` | Put empty values at the end (`last`) or the start (`first`). |

</details>
<!-- /gen -->

### `reset_index`

Renumbers the rows from 0.

Filtering leaves holes in the row labels (0, 2, 5…), which is harmless. Use this node when you want clean numbers, or turn off `drop` to bring useful labels, such as dates, back into a column.

<!-- gen: node reset_index -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `drop` | on | Throw the old row labels away. Turn off to keep them as a column. |
| `index_name` | `index` | Name of the column that receives the old labels. *Shown when `drop` is off.* |

</details>
<!-- /gen -->

## Choosing rows and columns

### `row_filter`

Keeps the rows that match a condition.

For example *price > 100* or *city contains "port"*. For two conditions, use two nodes in a row: a row must pass both.

<!-- gen: node row_filter -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `mode` | `position` | Choose rows by their place in the table (`position`) or by what a column contains (`value`). |
| `position_op` | `<` | The comparison to make. Choices: `>`, `>=`, `<`, `<=`. *Shown when `mode` is `position`.* |
| `position_value` | `0` | Row number to compare with, counting from 0. *Shown when `mode` is `position`.* |
| `column` | *blank* | The column to look at. *Shown when `mode` is `value`.* |
| `value_op` | `==` | The comparison to make. The list adapts to the column: text columns offer tests such as contains. *Shown when `mode` is `value`.* |
| `value` | *blank* | The value to compare with. *Shown when `mode` is `value`.* |

</details>
<!-- /gen -->

### `column_filter`

Keeps or removes columns.

Use it before a model, so that names and identifiers are not treated as information to learn from.

<!-- gen: node column_filter -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns. With none ticked, the table passes through unchanged. |
| `mode` | `keep` | `keep` keeps only the ticked columns; `drop` removes them. |

</details>
<!-- /gen -->

### `dtype_filter`

Keeps columns of a certain kind, such as all the numbers.

Useful before [`pca`](statistics.md#pca) or [`tsne`](statistics.md#tsne), which use every numeric column they receive.

<!-- gen: node dtype_filter -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `kinds` | *blank* | Kinds of column to keep. `other` covers dates, yes/no and shapes. Choices: `str`, `category`, `numeric`, `other`. |

</details>
<!-- /gen -->

## Values and types

### `change_type`

Converts a column to another type, such as text to a number or a date.

Needed when a column *looks* right but behaves wrongly: numbers that will not add up, dates that sort oddly. If a few values cannot be converted, set `errors` to `coerce` to leave those cells empty instead of stopping.

<!-- gen: node change_type -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The column to act on. |
| `target_type` | `str` | The new kind: `str` (text), `category`, `bool` (yes/no), `int` (whole number), `float` (decimal) or `datetime`. Only conversions that suit the column are listed. |
| `datetime_format` | *blank* | How the dates are written, e.g. `%d/%m/%Y`. Blank guesses. See [date patterns](../features.md#date-patterns). *Shown when `target_type` is `datetime`.* |
| `errors` | `raise` | When a value cannot be converted: `raise` stops with an error, `coerce` leaves the cell empty. |

</details>
<!-- /gen -->

### `fill_na`

Fills empty cells.

`median` is a safe choice for numbers, `most frequent` for text, and `forward fill` for a series where a value holds until the next one. Filling invents data, so prefer [`drop_na`](#drop_na) when only a few rows are affected.

<!-- gen: node fill_na -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns to fill. With none ticked, nothing changes. |
| `method` | `forward fill` | What to put in the gaps. `forward fill` copies the value above and `backward fill` the one below; `mean` and `median` need a numeric column; `most frequent`, `zero` or your own `constant`. |
| `value` | *blank* | The value to write in the gaps. *Shown when `method` is `constant`.* |

</details>
<!-- /gen -->

### `scaler`

Puts numeric columns on the same scale.

Some models measure distances between rows ([`knn_fit`](model.md#knn_fit), [`svm_fit`](model.md#svm_fit)). Without scaling, a salary in thousands drowns out an age in years. Tree models do not need it.

<!-- gen: node scaler -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | The numeric columns to rescale. Blank does them all. |
| `method` | `standard` | `standard` centres on 0 with a typical spread of 1. `minmax` squeezes into a range. `maxabs` divides by the largest value, keeping zeros at zero. |
| `with_mean` | on | Centre on 0. *Shown when `method` is `standard`.* |
| `with_std` | on | Bring the spread to 1. *Shown when `method` is `standard`.* |
| `feature_range_min` | `0` | Bottom of the new range. *Shown when `method` is `minmax`.* |
| `feature_range_max` | `1` | Top of the new range. *Shown when `method` is `minmax`.* |

</details>
<!-- /gen -->

### `one_hot_encode`

Turns a text column into one 0/1 column per value.

Models need numbers. A `colour` column becomes `colour_red`, `colour_blue`, and so on. Avoid it on columns with hundreds of values, which would create hundreds of columns.

<!-- gen: node one_hot_encode -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns to convert. With none ticked, every text column is converted. |
| `drop_first` | off | Leave out the first category, since the others imply it. Turn on before a linear regression. |
| `replace` | on | Remove the original columns. Off keeps both. |

</details>
<!-- /gen -->

### `ordinal_encode`

Turns a text column into one column of numbers: 0, 1, 2…

Compact, and fine for tree models. The numbers follow alphabetical order, so other models may wrongly read *2* as "more than" *1*. Prefer [`one_hot_encode`](#one_hot_encode) for those.

<!-- gen: node ordinal_encode -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | Tick the columns to convert. With none ticked, every text column is converted. |
| `replace` | on | Remove the original columns. Off adds new ones ending in `_ordinal`. |

</details>
<!-- /gen -->

### `rename_categories`

Renames the values of a text column.

Use it for clearer chart labels, or to merge spellings: give *Paris* and *paris* the same new name.

<!-- gen: node rename_categories -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The text or yes/no column whose values to rename. |
| `renames` | *blank* | A table of the current values, each with a box for the new name. Blank keeps the old name; giving two values the same name merges them. |

</details>
<!-- /gen -->

## Summarising and reshaping

### `group_by`

Gives one row per group, with every other column summarised the same way.

For example, total sales per shop. Columns that cannot be summarised that way, such as text in an average, are left out. To choose the columns yourself, use [`aggregate`](#aggregate).

<!-- gen: node group_by -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `by` | *blank* | The columns whose values define the groups. With none ticked, nothing changes. |
| `method` | `sum` | How each group's values become one: their `sum`, `mean`, `count`, and so on. Choices: `sum`, `mean`, `count`, `min`, `max`, `median`, `std`, `size`, `first`, `last`. |
| `dropna` | on | Ignore rows whose group is missing. |

</details>
<!-- /gen -->

### `aggregate`

Gives one row per group, with the columns and summaries you choose.

For example, the average *and* the highest price per shop. The results are named after both: `price_mean`, `price_max`.

<!-- gen: node aggregate -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `by` | *blank* | The columns whose values define the groups. With none ticked, the whole table becomes one row. |
| `columns` | *blank* | The columns to summarise. With none ticked, all the others. |
| `functions` | *blank* | The summaries to compute. Each makes a column named like `price_mean`. `nunique` counts different values. Choices: `sum`, `mean`, `count`, `min`, `max`, `median`, `std`, `var`, `first`, `last`, `nunique`. |

</details>
<!-- /gen -->

### `bin`

Cuts a numeric column into ranges.

Turns an age into *child*, *adult*, *senior*: set `method` to `explicit`, `cut_points` to `17; 64`, `output_type` to `string` and `labels` to `child, adult, senior`. A value equal to a limit goes in the lower range.

<!-- gen: node bin -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 7 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The numeric column to cut into ranges. |
| `output_name` | *blank* | Name of the new column. Blank uses the old name followed by `_bin`. |
| `method` | `equal_width` | `equal_width`: ranges of the same size. `quantile`: ranges holding the same number of rows. `explicit`: you choose the limits. |
| `bin_count` | `4` | How many ranges. *Shown when `method` is not `explicit`.* |
| `cut_points` | *blank* | The limits, separated by semicolons: `10; 20; 30` makes four ranges. *Shown when `method` is `explicit`.* |
| `output_type` | `category` | What the new column holds: the range itself (`category`), its number (`integer`), your own names (`string`), or yes/no for two ranges (`bool`). |
| `labels` | *blank* | Your names for the ranges, separated by commas, one per range. *Shown when `output_type` is `string`.* |

</details>
<!-- /gen -->

### `concat`

Stacks two tables, one under the other or side by side.

For example January's file and February's file. Columns are matched by name. To match *rows* by a shared identifier, use [`merge`](#merge).

<!-- gen: node concat -->
**Takes** `df1` (table), `df2` (table, optional) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `axis` | `rows` | `rows` puts the second table under the first; `columns` puts it beside. |
| `join` | `outer` | `outer` keeps every column; `inner` keeps only those in both tables. |
| `reset_index` | off | Renumber the rows from 0. |

</details>
<!-- /gen -->

### `merge`

Joins two tables that share a column, such as a customer number.

If the result has more rows than you expected, the key is probably repeated in the second table: each match creates a row. If it has fewer, some keys were not found; set `how` to `left` to keep every row of the first table.

<!-- gen: node merge -->
**Takes** `df1` (table), `df2` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `on` | *blank* | The columns that identify a row in both tables, such as a customer number. With none ticked, row labels are matched. |
| `how` | `inner` | Which rows to keep. `inner`: found in both tables. `left`: all of the first. `right`: all of the second. `outer`: everything. |
| `suffix_left` | `_x` | Added to the name of a first-table column when both tables have one with that name. |
| `suffix_right` | `_y` | The same, for the second table. |

</details>
<!-- /gen -->

### `pivot`

Spreads one column's values out into several columns.

From one row per *city and month* to one row per city with a column per month. Each combination must appear only once; otherwise use [`pivot_table`](#pivot_table).

<!-- gen: node pivot -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `index` | *blank* | The columns that identify each row of the result. |
| `columns` | *blank* | The column whose values become the new column names. |
| `values` | *blank* | The column that fills the cells. Blank uses all the others. |

</details>
<!-- /gen -->

### `unpivot`

The reverse of `pivot`: stacks several columns into two.

Charts and statistics usually want this "long" shape: one column saying *which month*, one holding *the value*.

<!-- gen: node unpivot -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `id_vars` | *blank* | Columns to repeat on every row, such as a name or a date. |
| `value_vars` | *blank* | Columns to stack. Blank stacks all the others. |
| `var_name` | `variable` | Name of the new column holding the old column names. |
| `value_name` | `value` | Name of the new column holding the values. |

</details>
<!-- /gen -->

### `pivot_table`

Makes a summary table, like a pivot table in a spreadsheet.

Rows from one column, columns from another, and a total, average or count in each cell.

<!-- gen: node pivot_table -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `index` | *blank* | The columns that identify each row of the result. |
| `columns` | *blank* | The columns whose values become the new column names. |
| `values` | *blank* | The columns to summarise. Blank uses every numeric column. |
| `functions` | *blank* | How values landing in the same cell are combined. Choices: `mean`, `sum`, `count`, `min`, `max`, `median`, `std`. |
| `fill_value` | *blank* | What to write in empty cells. Blank leaves them empty. |
| `margins` | off | Add a row and a column of totals, named All. |
| `dropna` | on | Leave out columns that are completely empty. |
| `observed` | off | Show only combinations that exist in the data. |

</details>
<!-- /gen -->

### `train_test_split`

Sets some rows aside to test a model honestly.

A model is judged on rows it has never seen. This node gives four outputs: `X_train` and `y_train` to learn from, `X_test` and `y_test` to check with. `X` holds the information used to predict, `y` the answer.

Every column except the target goes into `X`, so remove identifiers first with [`column_filter`](#column_filter). See the [prediction tutorial](../guide/tutorials/4-predict.md).

<!-- gen: node train_test_split -->
**Takes** `df` (table) · **Gives** `X_train` (table), `y_train` (single column), `X_test` (table), `y_test` (single column)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `target_column` | *you choose* | The column you want to predict. |
| `test_size` | `0.2` | Share of the rows kept aside for testing. `0.2` is 20%. |
| `random_state` | `42` | Any number. The same number gives the same random choices, so results can be repeated. |
| `shuffle` | on | Mix the rows first. Turn off for data in time order. |
| `stratify` | off | Keep the same mix of categories in both parts. For category targets only. |

</details>
<!-- /gen -->

### `covariance_matrix`

Shows how every pair of numeric columns moves together.

Turn on `normalize` to read it easily: 1 means the two columns rise together, -1 that one falls as the other rises, and 0 that there is no straight-line link.

<!-- gen: node covariance_matrix -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | The numeric columns to compare. Blank uses them all. |
| `normalize` | off | Give correlations, from -1 to 1, instead of covariances. Much easier to read. |
| `ddof` | `1` | Advanced: `1` treats the data as a sample, `0` as the whole population. *Shown when `normalize` is not on.* |

</details>
<!-- /gen -->

## Dates and time

### `combine_datetime`

Builds one date column from separate year, month and day columns.

Map only the parts you have. With just a year and a month, each date is the first of the month, or the last if you turn on `last_of_period`.

<!-- gen: node combine_datetime -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `mapping` | *blank* | Say which column holds the year, the month, the day, and so on. Leave the others blank. |
| `datetime_format` | *blank* | How the dates are written, when a single text column holds them. Blank guesses. |
| `display_format` | *blank* | How dates are shown in tables and charts. The column stays a real date whatever you choose. |
| `last_of_period` | off | Use the last day of the period instead of the first: February 2020 becomes 2020-02-29. |
| `output_column` | `datetime` | Name of the new date column. |
| `replace` | off | Remove the columns the date was made from. |

</details>
<!-- /gen -->

### `split_datetime`

Breaks a date into year, month, weekday and so on.

Use it to compare weekdays, or to give a model the month as information.

<!-- gen: node split_datetime -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The date column to split. |
| `mode` | `components` | `components` makes one number column per part; `string` makes one text column. |
| `parts` | `year`, `month`, `day` | The parts to extract. `dayofweek` counts from 0 for Monday. Choices: `year`, `quarter`, `month`, `week`, `dayofyear`, `day`, `dayofweek`, `hour`, `minute`, `second`. *Shown when `mode` is `components`.* |
| `datetime_format` | `%Y-%m-%d` | How to write the date as text, e.g. `%B %Y` for March 2024. *Shown when `mode` is `string`.* |
| `replace` | off | Remove the original column once the new one is made. |

</details>
<!-- /gen -->

### `resample_datetime`

Changes the spacing of a time series, for example from daily to monthly.

Numbers are combined with `agg`: use `sum` for sales, `mean` for temperatures. Text columns keep the first value of each period. Going the other way, from monthly to daily, creates gaps that `fill` can fill.

<!-- gen: node resample_datetime -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `datetime_column` | *you choose* | The date column. |
| `rule` | `D` | The new spacing: `YS` year, `QS` quarter, `MS` month, `W` week, `D` day, `h` hour, `min` minute, `s` second. A number in front multiplies it, as in `15min`. |
| `last_of_period` | off | Label each period with its last day instead of its first. |
| `agg` | `mean` | How rows falling in the same period are combined. `ohlc` gives first, highest, lowest and last. Choices: `mean`, `sum`, `median`, `min`, `max`, `first`, `last`, `count`, `ohlc`. |
| `fill` | `none` | What to do with periods that have no rows: leave them empty (`none`), copy the previous (`ffill`) or next (`bfill`) value, draw a straight line between neighbours (`interpolate_linear`, `interpolate_time`), or take the `nearest`. |

</details>
<!-- /gen -->

### `diff`

Calculates the change from one row to an earlier one.

Turns a level into a change: sales into growth. Rows must be in time order first. The first row has nothing before it, so it is empty by default.

<!-- gen: node diff -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `columns` | *blank* | The columns to compare with earlier rows. Blank does every numeric column. |
| `lags` | `1` | How many rows back to compare with. Several are allowed: `1, 7, 30`. |
| `first_value` | `nan` | What to write in the first rows, which have nothing before them: empty (`nan`), `zero`, or the original value (`keep_original`). |
| `replace` | off | Keep only the new columns. |

</details>
<!-- /gen -->

## Maps: preparing

### `dataframe_to_geo`

Turns a table with longitude and latitude columns into a map table.

Longitude is x, latitude is y. If your points land in the wrong place, the two are probably swapped.

<!-- gen: node dataframe_to_geo -->
**Takes** `df` (table) · **Gives** `gdf` (map table)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `source` | `xy` | `xy`: two columns of coordinates. `wkt`: one column of shapes written as text. |
| `x_column` | *blank* | The longitude, or x. *Shown when `source` is `xy`.* |
| `y_column` | *blank* | The latitude, or y. *Shown when `source` is `xy`.* |
| `wkt_column` | *blank* | The column holding the shapes as text. *Shown when `source` is `wkt`.* |
| `crs` | `EPSG:4326` | The map system, as an EPSG code. `EPSG:4326` is ordinary longitude and latitude. |

</details>
<!-- /gen -->

### `geo_to_dataframe`

Turns a map table back into an ordinary table.

<!-- gen: node geo_to_dataframe -->
**Takes** `gdf` (map table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `geometry` | `drop` | What becomes of the shapes: `drop` them, write them as text (`wkt`), or split points into two columns (`xy`). |
| `wkt_column` | `geometry_wkt` | Name of the text column. *Shown when `geometry` is `wkt`.* |
| `x_column` | `x` | Name of the x column. *Shown when `geometry` is `xy`.* |
| `y_column` | `y` | Name of the y column. *Shown when `geometry` is `xy`.* |

</details>
<!-- /gen -->

### `reproject`

Converts a map to another coordinate system, moving the coordinates.

Longitude and latitude are in degrees, which are no good for measuring. Convert to a system in metres for your country (`EPSG:2154` for France, `EPSG:27700` for Great Britain) for correct shapes.

<!-- gen: node reproject -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `crs` | `EPSG:3857` | The map system, as an EPSG code. `EPSG:4326` is ordinary longitude and latitude. |

</details>
<!-- /gen -->

### `set_crs`

Says which coordinate system a map already uses, without moving anything.

Only for a file that arrived without this information. To *convert*, use [`reproject`](#reproject).

<!-- gen: node set_crs -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `crs` | `EPSG:4326` | The map system, as an EPSG code. `EPSG:4326` is ordinary longitude and latitude. |
| `allow_override` | on | Replace the label even when the layer already has one. |

</details>
<!-- /gen -->

## Maps: combining layers

### `spatial_join`

Adds information from a second layer according to position.

For example, find which district each shop is in, or the nearest station to each house.

<!-- gen: node spatial_join -->
**Takes** `left` (map table), `right` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `mode` | `exact` | `exact` matches shapes that touch or contain each other; `nearest` finds the closest one. |
| `predicate` | `intersects` | The relation to look for. `intersects` (they touch or overlap) is the most forgiving. Choices: `intersects`, `within`, `contains`, `covers`, `covered_by`, `crosses`, `touches`, `overlaps`. *Shown when `mode` is `exact`.* |
| `how` | `inner` | Which rows to keep. `inner`: only matches. `left`: all of the first layer. `right`: all of the second. |
| `max_distance` | `0` | Ignore matches farther than this, in metres with `auto (UTM)`. `0` means no limit. *Shown when `mode` is `nearest`.* |
| `distance_col` | *blank* | Name of a new column for the distance. Blank does not add one. *Shown when `mode` is `nearest`.* |
| `project_to` | `auto (UTM)` | The map system used for measuring. `auto (UTM)` picks a suitable one in metres. Blank uses the layer's own, which must not be in degrees. *Shown when `mode` is `nearest`.* |

</details>
<!-- /gen -->

### `spatial_filter`

Keeps the shapes that touch, or lie inside, another layer.

Whole shapes are kept or dropped. To cut them at the edge, use [`geo_clip`](#geo_clip).

<!-- gen: node spatial_filter -->
**Takes** `gdf` (map table), `mask` (map table, optional) · **Gives** `gdf` (map table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `predicate` | `intersects` | The relation to look for. `disjoint` means they do not touch at all. Choices: `intersects`, `within`, `contains`, `crosses`, `disjoint`. |
| `bbox` | *blank* | A rectangle as `left,bottom,right,top`, used when no `mask` is wired. |
| `negate` | off | Keep the shapes that do not match instead. |

</details>
<!-- /gen -->

### `geo_clip`

Cuts a layer to the outline of another, like a cookie cutter.

<!-- gen: node geo_clip -->
**Takes** `gdf` (map table), `mask` (map table) · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `keep_geom_type` | off | Drop leftovers of another kind, such as a line where a polygon only touched the edge. |

</details>
<!-- /gen -->

### `geo_overlay`

Combines two layers of areas: their overlap, their union or their difference.

Each piece keeps the information of both layers. For example, the part of each district covered by forest.

<!-- gen: node geo_overlay -->
**Takes** `left` (map table), `right` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `how` | `intersection` | `intersection`: the shared area. `union`: everything, cut where layers overlap. `identity`: all of the first, cut by the second. `symmetric_difference`: areas in only one layer. `difference`: the first minus the second. |
| `keep_geom_type` | on | Keep only pieces of the same kind as the first layer. |

</details>
<!-- /gen -->

## Maps: changing shapes

### `geo_dissolve`

Merges the shapes of a group into one.

For example, towns into regions.

<!-- gen: node geo_dissolve -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `by` | *blank* | The columns whose values define what to merge. With none ticked, everything becomes one shape. |
| `aggfunc` | `first` | How the other columns are combined. Choices: `first`, `last`, `sum`, `mean`, `min`, `max`, `count`. |
| `as_index` | off | Keep the group as row labels rather than a column. |

</details>
<!-- /gen -->

### `geo_explode`

Splits a shape made of several parts into one row per part.

For example, a country into its islands.

<!-- gen: node geo_explode -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `index_parts` | off | Add a `part` column numbering the pieces. |

</details>
<!-- /gen -->

### `geo_buffer`

Grows every shape by a distance.

For example, everything within 500 metres of a school.

<!-- gen: node geo_buffer -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 7 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `distance` | `1000` | How far to grow, in metres with `auto (UTM)`. A negative number shrinks. |
| `project_to` | `auto (UTM)` | The map system used for measuring. `auto (UTM)` picks a suitable one in metres. Blank uses the layer's own, which must not be in degrees. |
| `cap_style` | `round` | How the ends of lines look. Choices: `round`, `flat`, `square`. |
| `join_style` | `round` | How corners look. Choices: `round`, `mitre`, `bevel`. |
| `segments` | `8` | Smoothness of the curves. Higher is rounder. |
| `single_sided` | off | Grow lines on one side only. |
| `dissolve` | off | Merge all the results into one shape. |

</details>
<!-- /gen -->

### `geometry_op`

Replaces each shape with a simpler or derived one, such as its centre.

<!-- gen: node geometry_op -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `operation` | `centroid` | `centroid`: the centre. `representative_point`: a point sure to be inside. `convex_hull` and `concave_hull`: a wrapper around the shape. `envelope`: its rectangle. `boundary` and `exterior_ring`: its outline. `simplify`: fewer corners. `make_valid`: repairs a broken shape. |
| `tolerance` | `0` | How much detail to remove, in the layer's units. *Shown when `operation` is `simplify`.* |
| `preserve_topology` | on | Avoid producing broken shapes. *Shown when `operation` is `simplify`.* |
| `ratio` | `0.3` | How closely to wrap. `0` hugs the shape; `1` is the convex hull. *Shown when `operation` is `concave_hull`.* |

</details>
<!-- /gen -->

### `geo_measures`

Adds measurements of each shape as new columns, such as its area.

Divide by 1,000,000 to turn square metres into square kilometres.

<!-- gen: node geo_measures -->
**Takes** `gdf` (map table) · **Gives** `gdf` (map table)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `area` | on | Add the area, in square metres with `auto (UTM)`. |
| `length` | off | Add the length, or the perimeter of a polygon. |
| `centroid_x` | off | Add the x of the centre. |
| `centroid_y` | off | Add the y of the centre. |
| `bounds` | off | Add the edges of the surrounding rectangle. |
| `geom_type` | off | Add the kind of shape (Point, Polygon…). |
| `num_points` | off | Add how many corners each shape has. |
| `is_valid` | off | Add whether each shape is well formed. |
| `measure_crs` | `auto (UTM)` | The map system used for measuring. `auto (UTM)` picks a suitable one in metres. |

</details>
<!-- /gen -->

## Your own calculation

### `custom_operation`

Runs a few lines of Python of your own on the table.

The table is called `df`. One line is often enough:

```python
df["revenue"] = df["units"] * df["price"]
```

For a logarithm or a square root of a whole column, write `np.log(df["price"])` or `np.sqrt(df["price"])`. Other useful lines: `df = df.rename(columns={"old": "new"})` renames a column, and `df = df.drop_duplicates()` removes repeated rows.

<!-- gen: node custom_operation -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `code` | *blank* | Python code. The table is called `df`; change it or assign a new one. `pd`, `np` and common maths functions are ready to use; `import` and opening files are not allowed. |

</details>
<!-- /gen -->
