# Exporter nodes

An Exporter (brown) is the end of a pipeline. It writes a result to a file, or sends a chart to the Dashboard.

**Good to know:** an Exporter writes its file again on **every** run, including the automatic ones, and replaces the previous version without asking. Choose a file name you do not mind overwriting.

<!-- gen: index -->
**[Every exporter](#every-exporter)**

| Node | In one line |
|---|---|
| [`export_figure`](#export_figure) | Saves a chart as an image or a PDF. |
| [`export_table`](#export_table) | Saves a table as CSV, Excel or another format. |
| [`export_geodata`](#export_geodata) | Saves a map table in a format mapping software can open. |
| [`export_to_dashboard`](#export_to_dashboard) | Sends a chart to the [Dashboard tab](../panels/dashboard.md). |
<!-- /gen -->

## Every exporter

### `export_figure`

Saves a chart as an image or a PDF.

For a screen or a slide, `png` at 150 is fine. For print, use `pdf`, or `png` at 300. `pdf` and `svg` stay sharp however far you zoom.

<!-- gen: node export_figure -->
**Takes** `figure` (chart) · **Gives** nothing

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | Where to save. The right extension is added if missing. |
| `format` | `png` | `png` and `jpeg` for the web and documents, `pdf` and `svg` stay sharp at any size, `tiff` and `eps` for some publishers, `webp` for light web images. |
| `dpi` | `150` | Sharpness of the image formats. 150 for screens, 300 for print. |
| `transparent` | off | No background colour. |
| `bbox_tight` | on | Trim the empty space around the chart. |

</details>
<!-- /gen -->

### `export_table`

Saves a table as CSV, Excel or another format.

Choose `xlsx` for a colleague who uses Excel, `csv` for anything else, and `parquet` to reload a large table in Ruyso later.

<!-- gen: node export_table -->
**Takes** `table` (table) · **Gives** nothing

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | Where to save. The right extension is added if missing. |
| `format` | `csv` | `csv` opens anywhere, `xlsx` is Excel, `tsv` uses tabs, `json` is for websites, `parquet` and `feather` are compact and keep column types. |
| `include_index` | off | Also write the row labels as a first column. |
| `sheet_name` | `Sheet1` | Name of the Excel sheet. *Shown when `format` is `xlsx`.* |

</details>
<!-- /gen -->

### `export_geodata`

Saves a map table in a format mapping software can open.

`geojson` suits the web, `gpkg` suits QGIS.

<!-- gen: node export_geodata -->
**Takes** `gdf` (map table) · **Gives** nothing

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `filepath` | *you choose* | Where to save. The right extension is added if missing. A Shapefile creates several files that must stay together. |
| `format` | `geojson` | `geojson` opens almost anywhere, `gpkg` is the modern choice for QGIS, `geoparquet` and `geofeather` are compact, `shapefile` is the older standard. |
| `layer_name` | *blank* | Name of the layer inside the file. *Shown when `format` is `gpkg`.* |

</details>
<!-- /gen -->

### `export_to_dashboard`

Sends a chart to the [Dashboard tab](../panels/dashboard.md).

Right-click a chart node and choose **Add to Dashboard**: the node is created and wired for you. To show a table on the Dashboard, put a [`table_viewer`](grapher.md#table_viewer) before it.

<!-- gen: node export_to_dashboard -->
**Takes** `figure` (chart) · **Gives** nothing

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `title` | *blank* | Heading shown above the figure on the Dashboard. Blank means none. |

</details>
<!-- /gen -->
