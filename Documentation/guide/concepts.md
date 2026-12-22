# How Ruyso works

Read this page once: every other page relies on these few words.

## The idea

You build a chain of steps. Each step does one thing to your data and hands the result to the next. That chain is a **pipeline**.

![The Pipeline tab, with four nodes wired together](../images/tutorials/1_first_chart.png)

In the picture, the first box loads a table of penguins, the second removes incomplete rows, the third draws a chart, and the last one places it in a report. Your original file is never changed.

## The words

| Word | Meaning |
|---|---|
| **Table** | Your data, in rows and columns. One row is one thing (a sale, a patient, a penguin). One column is one fact about it. |
| **Node** | A box on the canvas: one step of the work. |
| **Canvas** | The area with dots where you place the nodes. |
| **Port** | A small circle on the edge of a node. Data enters on the left and leaves on the right. |
| **Wire** | The line that carries data from one node to the next. |
| **Setting** | A choice you make for a node, in the Options panel on the right. |

## The six families of nodes

The colour of a node tells you its family, called the **macro type**. Inside a family, the **micro type** is the exact node.

| Macro type | Colour | What it is for |
|---|---|---|
| [Data Loader](../nodes/loading.md) | blue | bring data in |
| [Transformer](../nodes/transform.md) | orange | clean and reshape a table |
| [Model](../nodes/model.md) | green | learn from data, then predict |
| [Statistics](../nodes/statistics.md) | grey | test, measure, forecast |
| [Grapher](../nodes/grapher.md) | purple | draw charts and maps |
| [Exporter](../nodes/export.md) | brown | save the results |

## What goes into what

A wire only makes sense between ports that carry the same kind of thing:

| What travels | Comes from | Goes to |
|---|---|---|
| table | loaders, transformers, many statistics | almost everywhere |
| map table (a table with places in it) | map loaders, `dataframe_to_geo` | map nodes |
| chart | graphers | `export_figure`, `export_to_dashboard` |
| fitted model | model nodes, forecasting nodes | `predict`, `model_scores`, diagnostic charts |

An output can feed as many nodes as you like. Some inputs are optional; the node pages say which.

## It runs by itself

Whenever you change something, Ruyso runs the steps concerned in the background. The dot on each node shows where it stands:

| Dot | Meaning |
|---|---|
| green | done |
| blue | working |
| red | something went wrong: look at the [Problems panel](../panels/problems.md) |
| grey | not run: an input is missing, or an earlier step failed |

## Types of column

What you can do with a column depends on its type, which the [Table tab](../panels/table.md) shows:

| Type | Example | Shown as |
|---|---|---|
| whole number | 12 | `int64` |
| decimal number | 12.5 | `float64` |
| text | Coffee | `str` |
| category (text with a fixed list of values) | small, medium, large | `category` |
| yes/no | True | `bool` |
| date | 2024-03-15 | `datetime64` |

Two things surprise most beginners:

- **A number can be stored as text**, for example because of a `€` sign or a decimal comma. It then refuses calculations. See [Troubleshooting](troubleshooting.md#my-numbers-are-treated-as-text).
- **An empty cell is a missing value**, not a zero. Many nodes cannot work with gaps, so you either remove the rows ([`drop_na`](../nodes/transform.md#drop_na)) or fill them ([`fill_na`](../nodes/transform.md#fill_na)).

## How to read the node pages

In the app, you need not look for them: select a node, and the **Documentation** tab under the canvas shows its page.

Each node has a short explanation, a line saying what it takes and gives, and a fold-out table of all its settings. You rarely need the whole table: the defaults are sensible.

- **Names.** The documentation writes `color_by`. The app shows the same setting as **color by**.
- **Default.** The value you get if you touch nothing. *You choose* means the node waits for you; *blank* means it is empty, and that is fine.
- **Shown when…** Some settings only appear once another one makes them useful.

**Next:** build [your first chart](tutorials/1-first-chart.md), or find a task in [I want to…](i-want-to.md)
