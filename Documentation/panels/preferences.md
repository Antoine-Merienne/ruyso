# Preferences

Choices that apply to the whole app. Open them with Cmd+, (Ctrl+,) or **Edit ▸ Preferences…** (on a Mac, look in the **Ruyso** menu).

![The Preferences window](../images/screens/preferences.png)

Nothing changes until you click **Apply** or **OK**. The defaults suit most people.

## General

| Preference | Default | What it does |
|---|---|---|
| **Restore window size and position** | on | Reopen the window where you left it. |
| **Ask before discarding unsaved changes** | on | Warn you when closing without saving. Keep it on. |
| **Default folder** | *blank* | Where file windows open. Blank uses the last folder. |

## Appearance

| Preference | Default | What it does |
|---|---|---|
| **Theme** | Follow the system | Light or dark. |
| **Accent colour** | *blank* | The colour of buttons and selections. |
| **Interface font size** | 0 | Size of the app's text. 0 follows your computer. |
| **Canvas grid** | Dots | The pattern behind the nodes. |
| **Grid spacing** | 20 | Space between the steps nodes snap to. |
| **Snap nodes to the grid** | off | Line nodes up as you move them. |
| **Show figure previews on nodes** | on | The small charts under chart nodes. |
| **Preview size** | 180 | Their width. |
| **Show the run log panel** | on | The area under the canvas. |

## Execution

| Preference | Default | What it does |
|---|---|---|
| **Run automatically as the pipeline changes** | on | Same as the **auto** pill. |
| **Wait after an edit** | 450 | Pause before an automatic run, in milliseconds. Raise it if runs start while you are still typing. |
| **Re-render figures during auto-run** | on | Off leaves charts as they are until you press **Run Pipeline**. Faster with many charts. |
| **Stop at the first error** | off | Off runs everything that can be run, so you see all the problems at once. |

## Toolbox

Switch off the families of nodes you never use, to shorten the menus. Loading, Transform and Charts always stay on. You can switch off **Export**, **Machine learning**, **Statistics & time series** and **Geo / maps**; without maps, the app also starts faster the next time.

**Enable all** brings everything back, and **Only essentials** keeps the minimum. Ruyso will not switch off a family you are using. If you open a pipeline that needs one, it offers to switch it back on.

## Cache

Ruyso keeps the results of slow steps on your disk, to reuse them.

| Preference | Default | What it does |
|---|---|---|
| **Cache results on disk** | on | Off recalculates everything each time you start the app. |
| **Location** | | Where the results are kept. |
| **Currently using** | | The space they take. |
| **Maximum size** | 2 GB | The oldest results go first. Checked when the app starts. |
| **Trim to the limit now** | | Makes room straight away. |
| **Clear cache** | | Deletes these results. Safe: it only costs time. |

## Chart defaults

These apply to charts you create *from now on*. Existing ones do not change.

| Preference | Default | What it does |
|---|---|---|
| **Figure width**, **Figure height** | 0 | In inches. 0 lets each chart use the size that suits it. |
| **Figure resolution** | 0 | Dots per inch. 0 is automatic. |
| **Continuous colormap** | *blank* | Colours for numbers. |
| **Categorical colormap** | *blank* | Colours for categories. |
| **Plot style** | `seaborn-v0_8-whitegrid` | The overall look: background, grid, lines. |
| **Plot font** | *blank* | The font of the charts. |

## Export

Starting values for new Exporter nodes.

| Preference | Default | What it does |
|---|---|---|
| **Figure format** | `png` | `pdf` or `svg` stay sharp at any size. |
| **Figure resolution** | 150 | Dots per inch. 300 for printing. |
| **Transparent background** | off | Useful on coloured slides. |
| **Trim whitespace around the figure** | on | Cut the empty margins. |
| **Table format** | `csv` | `xlsx` for Excel. |
| **Default export folder** | *blank* | Where **Browse…** and **Dashboard ▸ Exporter…** open. Blank is next to your pipeline. |

## Dashboard

| Preference | Default | What it does |
|---|---|---|
| **Show the alignment grid** | off | Helps to place blocks by eye. |
| **Snap blocks to the grid** | off | Line blocks up as you move them. |
| **Grid spacing** | 20 | Space between the grid lines. |
| **Exported page size** | Fit the content | Or A4, or Letter. For PDF exports. |
| **Export resolution** | 200 | For PNG exports. |
| **Title font**, **Text font** | *blank* | Fonts of new texts. |

## Data

| Preference | Default | What it does |
|---|---|---|
| **Rows to show in the Table tab** | 5000 | More is slower. Your pipeline always uses every row. |
| **Decimal places** | 4 | For display only: nothing is rounded in the data. |
| **Show missing values as** | *blank* | Type `–` or `NA` to make gaps visible. |
| **CSV separator** | `,` | For new file loaders. Set it to `;` if most of your files use it. |
| **CSV encoding** | `utf-8` | For new file loaders. |
| **CSV decimal point** | `.` | For new file loaders. Set it to `,` for files that write `12,5`. |

## Advanced

| Preference | Default | What it does |
|---|---|---|
| **Verbose run log** | off | Print every result in full in the Log. Slow with large tables. |
| **Settings folder** | | Where your preferences and colours are stored. |
| **Reset all preferences** | | Back to the defaults. Your pipelines are not touched. |
