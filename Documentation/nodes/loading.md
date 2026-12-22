# Data Loader nodes

Every pipeline starts here. A Data Loader (blue) reads a file and hands its table to the next node. The file itself is never changed.

**Which one?** Match the node to the file's ending. No file yet? Use [`example_data`](#example_data).

| Your file | Node |
|---|---|
| `.csv`, `.tsv`, `.txt` | [`csv_loader`](#csv_loader) |
| `.xlsx`, `.xls` | [`excel_loader`](#excel_loader) |
| `.json`, `.jsonl` | [`json_loader`](#json_loader) |
| `.parquet`, `.feather` | [`parquet_loader`](#parquet_loader), [`feather_loader`](#feather_loader) |
| `.dta` | [`stata_loader`](#stata_loader) |
| a web address (`https://…`) | [`web_loader`](#web_loader), or paste it into any loader above |
| `.geojson`, `.shp`, `.gpkg` | [`geojson_loader`](#geojson_loader), [`shapefile_loader`](#shapefile_loader), [`geopackage_loader`](#geopackage_loader) |

A loader runs as soon as the file is chosen, and reads it again on every run, so changes you make to the file are picked up.

<!-- gen: index -->
**[Tables](#tables)**

| Node | In one line |
|---|---|
| [`csv_loader`](#csv_loader) | Reads a CSV file: plain text with one row per line and a separator between columns. |
| [`excel_loader`](#excel_loader) | Reads one sheet of an Excel workbook. |
| [`json_loader`](#json_loader) | Reads a JSON file, the format many websites and programs export. |
| [`fixed_width_loader`](#fixed_width_loader) | Reads text files where columns are lined up with spaces instead of a separator. |
| [`parquet_loader`](#parquet_loader) | Reads a Parquet file, a compact format made for large tables. |
| [`feather_loader`](#feather_loader) | Reads a Feather file, a format made for quick exchange between programs. |
| [`stata_loader`](#stata_loader) | Reads a Stata `.dta` file. |

**[From the web](#from-the-web)**

| Node | In one line |
|---|---|
| [`web_loader`](#web_loader) | Downloads a table from a web address: an open-data portal, a statistics office's API, a file shared online. |

**[Maps](#maps)**

| Node | In one line |
|---|---|
| [`geojson_loader`](#geojson_loader) | Reads a GeoJSON file, the most common map format on the web. |
| [`shapefile_loader`](#shapefile_loader) | Reads a Shapefile, the long-standing format of mapping software. |
| [`geopackage_loader`](#geopackage_loader) | Reads one layer of a GeoPackage, the modern format used by QGIS. |
| [`geoparquet_loader`](#geoparquet_loader) | Reads a map saved as Parquet: compact and quick for large maps. |
| [`geofeather_loader`](#geofeather_loader) | Reads a map saved as Feather. |

**[Example datasets](#example-datasets)**

| Node | In one line |
|---|---|
| [`example_data`](#example_data) | Loads one of 29 built-in datasets, with no file and no internet connection. |
<!-- /gen -->

## Tables

### `csv_loader`

Reads a CSV file: plain text with one row per line and a separator between columns.

This is the most common way to exchange data, and the one that goes wrong most often. Open the **Table** tab after loading and check three things:

- **Everything landed in one column?** The separator is wrong. Set `sep` to `;`.
- **Numbers shown as text, like `3,50`?** Set `decimal` to `,`.
- **Strange characters instead of accents?** Set `encoding` to `latin-1`.

If all your files are European, set these once in [Preferences ▸ Data](../panels/preferences.md#data) and every new loader starts with them.

<!-- gen: node csv_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `sep` | `,` | The character between columns. Use `;` for many European files and `\t` for tabs. |
| `encoding` | `utf-8` | How letters are stored. Try `latin-1` if accents look wrong. |
| `decimal` | `.` | The decimal sign: `.` or, in much of Europe, `,`. |

Plus 3 [date settings](#dates-in-text-files): `parse_dates`, `datetime_columns`, `datetime_format`.

</details>
<!-- /gen -->

### `excel_loader`

Reads one sheet of an Excel workbook.

It reads the first sheet unless you say otherwise. If a title sits above the column names, set `header_row` to the row that holds the names, counting from 0: for names on the third line, type `2`. For several sheets, use one node per sheet.

<!-- gen: node excel_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `sheet` | `0` | Name of the sheet, or its number counting from 0. |
| `header_row` | `0` | Row holding the column names, counting from 0. |

Plus 3 [date settings](#dates-in-text-files): `parse_dates`, `datetime_columns`, `datetime_format`.

</details>
<!-- /gen -->

### `json_loader`

Reads a JSON file, the format many websites and programs export.

Leave `orient` blank first. If the file has one record per line (often named `.jsonl`), turn on `lines`.

<!-- gen: node json_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `orient` | *blank* | How the file is laid out. Blank guesses. `records` is the usual list of objects. Choices: `records`, `columns`, `index`, `split`, `table`. |
| `lines` | off | Turn on when each line of the file is a separate record. |

Plus 3 [date settings](#dates-in-text-files): `parse_dates`, `datetime_columns`, `datetime_format`.

</details>
<!-- /gen -->

### `fixed_width_loader`

Reads text files where columns are lined up with spaces instead of a separator.

Older systems and statistical offices still produce these. The column widths are guessed; give them yourself in `widths` if a column is cut in the wrong place.

<!-- gen: node fixed_width_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `widths` | *blank* | Width of each column in characters, separated by commas. Blank guesses. |

Plus 3 [date settings](#dates-in-text-files): `parse_dates`, `datetime_columns`, `datetime_format`.

</details>
<!-- /gen -->

### `parquet_loader`

Reads a Parquet file, a compact format made for large tables.

It opens much faster than a CSV and remembers the type of each column, so there is nothing to fix afterwards. For a map saved as Parquet, use [`geoparquet_loader`](#geoparquet_loader).

<!-- gen: node parquet_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `columns` | *blank* | Read only these columns, separated by commas. Blank reads them all. |

</details>
<!-- /gen -->

### `feather_loader`

Reads a Feather file, a format made for quick exchange between programs.

It keeps column types, like Parquet. For a map saved as Feather, use [`geofeather_loader`](#geofeather_loader).

<!-- gen: node feather_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `columns` | *blank* | Read only these columns, separated by commas. Blank reads them all. |

</details>
<!-- /gen -->

### `stata_loader`

Reads a Stata `.dta` file.

Coded answers arrive with their labels (*Male*, *Female*). Turn off `convert_categoricals` to get the codes (1, 2) instead.

<!-- gen: node stata_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `convert_categoricals` | on | Use Stata's value labels (Male, Female) instead of the codes (1, 2). |

</details>
<!-- /gen -->

## From the web

### `web_loader`

Downloads a table from a web address: an open-data portal, a statistics office's API, a file shared online.

Paste the address into `url`. The node works out by itself whether it is a CSV, an Excel, a JSON or a Parquet file. The answer arrives exactly as the server sends it, so check the **Table** tab: statistics portals often send one row per value, which [`pivot_table`](transform.md#pivot_table) turns into one column per series.

**Downloaded once.** Ruyso keeps a copy of the data and reads that copy on every run, so editing the pipeline does not download it again, and it keeps working offline. To get the latest data, click **Download again** next to the address, or use **File ▸ Force Full Run**.

Every other loader accepts a web address too: paste it where the file path goes.

<!-- gen: node web_loader -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `url` | *you choose* | The web address of the data, starting with `https://`. |
| `format` | `auto` | What kind of file the address gives. `auto` tells from the data itself. Choices: `auto`, `csv`, `excel`, `json`, `parquet`. |
| `sep` | *blank* | The character between columns of a CSV. Blank detects it. *Shown when `format` is `auto` or `csv`.* |

Plus 3 [date settings](#dates-in-text-files): `parse_dates`, `datetime_columns`, `datetime_format`.

</details>
<!-- /gen -->

## Maps

These give a **map table**: an ordinary table with an extra column holding a point, a line or an area. You can wire it into any node that accepts a table.

### `geojson_loader`

Reads a GeoJSON file, the most common map format on the web.

<!-- gen: node geojson_loader -->
**Takes** nothing · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |

</details>
<!-- /gen -->

### `shapefile_loader`

Reads a Shapefile, the long-standing format of mapping software.

A Shapefile is really several files with the same name (`.shp`, `.shx`, `.dbf`, `.prj`). Choose the `.shp` and keep the others in the same folder.

<!-- gen: node shapefile_loader -->
**Takes** nothing · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |

</details>
<!-- /gen -->

### `geopackage_loader`

Reads one layer of a GeoPackage, the modern format used by QGIS.

One file can hold several layers. Type the name of the one you want in `layer`.

<!-- gen: node geopackage_loader -->
**Takes** nothing · **Gives** `gdf` (map table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |
| `layer` | *blank* | Which layer to read. Blank reads the first. |

</details>
<!-- /gen -->

### `geoparquet_loader`

Reads a map saved as Parquet: compact and quick for large maps.

<!-- gen: node geoparquet_loader -->
**Takes** nothing · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |

</details>
<!-- /gen -->

### `geofeather_loader`

Reads a map saved as Feather.

<!-- gen: node geofeather_loader -->
**Takes** nothing · **Gives** `gdf` (map table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | The file. Click **Browse…** to pick it, or paste a web address. |

</details>
<!-- /gen -->

## Example datasets

### `example_data`

Loads one of 29 built-in datasets, with no file and no internet connection.

Use it to try a node before bringing your own data. Good ones to start with:

| Dataset | One row is | Good for |
|---|---|---|
| `seaborn/penguins` | a penguin | charts, predicting a category, finding groups |
| `seaborn/tips` | a restaurant bill | comparing groups |
| `sklearn/diabetes` | a patient | predicting a number |
| `seaborn/titanic` | a passenger | cleaning gaps, predicting yes or no |
| `seaborn/flights` | a month | seasonal patterns |
| `statsmodels/co2` | a week | time series and forecasting |
| `statsmodels/macrodata` | a quarter | several economic series together |
| `statsmodels/engel` | a household | a first structural model |

In the `sklearn/…` datasets, the column to predict is called `target`.

<!-- gen: node example_data -->
**Takes** nothing · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `dataset` | `sklearn/iris` | Which dataset to load. Choices: `sklearn/iris`, `sklearn/wine`, `sklearn/diabetes`, `sklearn/breast_cancer`, `sklearn/linnerud`, `statsmodels/longley`, `statsmodels/macrodata`, `statsmodels/sunspots`, `statsmodels/anes96`, `statsmodels/stackloss`, `statsmodels/ccard`, `statsmodels/nile`, `statsmodels/engel`, `statsmodels/elnino`, `statsmodels/grunfeld`, `statsmodels/co2`, `seaborn/tips`, `seaborn/titanic`, `seaborn/penguins`, `seaborn/mpg`, `seaborn/flights`, `seaborn/diamonds`, `seaborn/planets`, `seaborn/taxis`, `seaborn/car_crashes`, `seaborn/geyser`, `seaborn/healthexp`, `seaborn/glue`, `seaborn/anscombe`. |

</details>
<!-- /gen -->

## Dates in text files

A date read from a text file is only text at first. Text sorts alphabetically, so `01/02/2020` comes before `15/07/2019`, and charts over time do not work.

Turn on `parse_dates` in the loader to fix this at the source. It converts only columns that clearly hold dates, so product codes and version numbers are left alone. If a date column is missed or misread, name it in `datetime_columns` and give its pattern in `datetime_format`.

The text loaders (`csv_loader`, `excel_loader`, `json_loader`, `fixed_width_loader`, `web_loader`) share these settings:

<!-- gen: group dates -->
| Setting | Default | What it does |
|---|---|---|
| `parse_dates` | off | Turn date columns into real dates while reading, so they sort and plot in time order. |
| `datetime_columns` | *blank* | Which columns hold dates, separated by commas. Blank finds them for you, converting only columns that clearly hold dates. *Shown when `parse_dates` is on.* |
| `datetime_format` | *blank* | How dates are written in the file, e.g. `%d/%m/%Y` for 31/12/2024. Blank guesses. See [date patterns](../features.md#date-patterns). *Shown when `parse_dates` is on.* |
<!-- /gen -->

Already loaded the table? [`change_type`](transform.md#change_type) converts a text column later on, and [`combine_datetime`](transform.md#combine_datetime) builds a date from separate year, month and day columns.
