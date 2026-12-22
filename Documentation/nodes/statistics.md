# Statistics nodes

A Statistics node (grey) answers a question about your data: is this difference real, are these two things linked, what comes next? The result is a table, which you read in the [Table tab](../panels/table.md).

**Which one?**

| My question | Node |
|---|---|
| Is the average different from a given value? | [`one_sample_test`](#one_sample_test) |
| Do groups differ? | [`independent_samples_test`](#independent_samples_test) |
| Did something change between before and after? | [`paired_test`](#paired_test) |
| Are two numbers linked? | [`correlation_test`](#correlation_test) |
| Are two categories linked? | [`association_test`](#association_test) |
| What explains this number, and how much? | [`regression`](#regression) |
| What comes next in this series? | [`auto_arima`](#auto_arima) |
| How do I summarise many columns? | [`pca`](#pca) |

## Reading a p-value

Most tests give a `pvalue`. It answers: *if there were really no effect, how often would chance alone give a result at least this strong?*

- **Below 0.05:** chance is an unlikely explanation. The result is usually called *significant*.
- **Above 0.05:** you cannot rule out chance. This does **not** prove there is no effect; you may simply have too little data.

Three habits keep you out of trouble. Look at the size of the effect, not only the p-value, because on a large table a tiny difference can be significant. Choose your test before looking at the results. And if you run many tests, correct them with [`multiple_testing`](#multiple_testing): one in twenty will look significant by chance.

`ci_low` and `ci_high`, when present, are the limits of the **confidence interval**, the range of plausible values.

<!-- gen: index -->
**[General tools](#general-tools)**

| Node | In one line |
|---|---|
| [`regression`](#regression) | Explains one column by others, and says how sure it is about each effect. |
| [`pca`](#pca) | Summarises many numeric columns in a few. |
| [`ica`](#ica) | Separates mixed signals into independent sources. |
| [`tsne`](#tsne) | Places similar rows close together on a flat picture. |
| [`multiple_testing`](#multiple_testing) | Corrects p-values when you have run many tests. |

**[Time series](#time-series)**

| Node | In one line |
|---|---|
| [`arima`](#arima) | Forecasts a series from its own past, with settings you choose. |
| [`auto_arima`](#auto_arima) | Finds good forecasting settings by itself, then forecasts. |
| [`var`](#var) | Models several series that influence one another, then forecasts them together. |
| [`seasonal_decompose`](#seasonal_decompose) | Splits a series into its trend, its repeating pattern and the rest. |

**[Tests](#tests)**

| Node | In one line |
|---|---|
| [`association_test`](#association_test) | Tests whether two text columns are linked. |
| [`correlation_test`](#correlation_test) | Tests whether two numeric columns move together. |
| [`independent_samples_test`](#independent_samples_test) | Tests whether a number differs between groups. |
| [`normality_test`](#normality_test) | Tests whether a column follows the bell-shaped curve. |
| [`one_sample_test`](#one_sample_test) | Tests whether a column's average differs from a given value. |
| [`paired_test`](#paired_test) | Compares two measurements made on the same rows. |
| [`resampling_test`](#resampling_test) | Tests by redrawing the data thousands of times, with few assumptions. |
| [`timeseries_test`](#timeseries_test) | Checks a series before you model it. |
| [`var_test`](#var_test) | Checks a `var` model, or asks whether one series helps predict another. |
| [`variance_test`](#variance_test) | Tests whether groups are equally spread out. |
<!-- /gen -->

## General tools

### `regression`

Explains one column by others, and says how sure it is about each effect.

Use this to *understand*. To *predict*, use the [Model nodes](model.md). In the `coeffs` table, each row reads: "when this column goes up by 1 and the others stay still, the result changes by `coef`". If `pvalue` is below 0.05 and the interval does not contain 0, the effect is significant. `const` is the starting value.

The columns must be numbers; convert text with [`one_hot_encode`](transform.md#one_hot_encode), with `drop_first` on. With `logit`, `probit` and `poisson`, a coefficient is not a direct change in the result: read its sign and its p-value.

<!-- gen: node regression -->
**Takes** `df` (table) · **Gives** `coeffs` (table), `residuals` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `model` | `ols` | `ols`: a number (ordinary regression). `logit` or `probit`: a yes/no outcome coded 0/1. `poisson`: counts. `rlm`: like `ols`, but resists extreme values. |
| `y_column` | *you choose* | The column to explain. |
| `x_columns` | *blank* | The columns that might explain it. |
| `add_intercept` | on | Let the line start anywhere rather than at zero. Leave on. |
| `robust_se` | `none` | Correct the uncertainty when the spread of errors is uneven. `HC3` is a good choice for small samples. Choices: `none`, `HC0`, `HC1`, `HC2`, `HC3`. *Shown when `model` is `ols`.* |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. |

</details>
<!-- /gen -->

### `pca`

Summarises many numeric columns in a few.

The new columns (PC1, PC2…) are ranked from the most informative to the least. `variance` says how much each one keeps, `loadings` what it is made of, and `scores` holds the new values. Draw them with [`pca_scree_plot`](grapher.md#pca_scree_plot) and [`pca_corr_circle`](grapher.md#pca_corr_circle).

It uses every numeric column, so drop identifiers first.

<!-- gen: node pca -->
**Takes** `df` (table) · **Gives** `scores` (table), `loadings` (table), `variance` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `n_components` | `0` | How many to keep. `0` keeps as many as possible. |
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `random_state` | `0` | Used only on very large tables. The same number gives the same result. |

</details>
<!-- /gen -->

### `ica`

Separates mixed signals into independent sources.

The classic example is several microphones recording several voices at once. To simply summarise columns, [`pca`](#pca) is the better choice.

<!-- gen: node ica -->
**Takes** `df` (table) · **Gives** `sources` (table), `mixing` (table)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `n_components` | `0` | How many to keep. `0` keeps as many as possible. |
| `algorithm` | `parallel` | Extract the signals all at once (`parallel`) or one by one (`deflation`). |
| `fun` | `logcosh` | Advanced: how independence is measured. `logcosh` suits most data. Choices: `logcosh`, `exp`, `cube`. |
| `whiten` | `unit-variance` | Advanced: how the signals are scaled. Choices: `unit-variance`, `arbitrary-variance`. |
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `max_iter` | `200` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `tsne`

Places similar rows close together on a flat picture.

Draw `tsne_1` against `tsne_2` with [`matplotlib_plot`](grapher.md#matplotlib_plot). Trust which points are *neighbours*, but not the distances between groups or their sizes. Try a few values of `perplexity`. The result keeps only the new columns; put it beside your table with [`concat`](transform.md#concat), `axis` set to `columns`.

<!-- gen: node tsne -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `n_components` | `2` | Number of dimensions of the picture: 2, or 3. |
| `perplexity` | `30` | Roughly how many neighbours each point pays attention to, usually 5 to 50. Must be below the number of rows. |
| `learning_rate` | `auto` | How fast points move. `auto` works for most data. |
| `max_iter` | `1000` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `metric` | `euclidean` | How distance between two rows is measured. Choices: `euclidean`, `manhattan`, `cosine`, `chebyshev`. |
| `init` | `pca` | Starting positions. `pca` gives steadier pictures. Choices: `pca`, `random`. |
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `multiple_testing`

Corrects p-values when you have run many tests.

Give it a table with a column of p-values. Read `adjusted_pvalue` in place of the original, or look at `reject`: *True* means still significant.

<!-- gen: node multiple_testing -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `pvalue_column` | *you choose* | The column holding the p-values. |
| `method` | `fdr_bh` | `fdr_bh` (the usual choice) and `fdr_by` limit the share of false discoveries. `bonferroni`, `holm` and `sidak` guard against even one. `combine_fisher` and `combine_stouffer` merge all the p-values into one. |
| `alpha` | `0.05` | The limit below which a result counts as significant. |

</details>
<!-- /gen -->

## Time series

These nodes read rows from top to bottom as time going forward. Sort by date first, and make sure the spacing is regular with [`resample_datetime`](transform.md#resample_datetime). The [forecasting tutorial](../guide/tutorials/6-forecast.md) walks through it.

### `arima`

Forecasts a series from its own past, with settings you choose.

If you do not know which `p`, `d` and `q` to use, start with [`auto_arima`](#auto_arima). Turn on `seasonal` for a yearly or weekly pattern. Wire `model` into [`forecast_plot`](grapher.md#forecast_plot) to see the result; the `forecast` table holds the numbers with their interval.

<!-- gen: node arima -->
**Takes** `df` (table) · **Gives** `fit` (table), `forecast` (table), `residuals` (table), `model` (fitted model)

<details>
<summary>All 12 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The series to forecast, with rows already in time order. |
| `p` | `1` | How many previous values the model looks at. |
| `d` | `0` | How many times to take differences to remove a trend. Usually 0 or 1. |
| `q` | `0` | How many previous errors the model corrects for. |
| `seasonal` | off | Add a repeating pattern, such as a yearly cycle. |
| `P` | `0` | Like `p`, one cycle back. *Shown when `seasonal` is on.* |
| `D` | `0` | Like `d`, one cycle back. `1` removes a repeating pattern. *Shown when `seasonal` is on.* |
| `Q` | `0` | Like `q`, one cycle back. *Shown when `seasonal` is on.* |
| `seasonal_periods` | `12` | Length of the cycle in rows: 12 for monthly data with a yearly cycle, 7 for daily data with a weekly one. *Shown when `seasonal` is on.* |
| `trend` | `c` | The built-in trend. `n`: none. `c`: a constant level. `t`: a straight slope. `ct`: both. |
| `forecast_periods` | `10` | How many steps ahead to predict, in the spacing of your data (months, days…). |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. |

</details>
<!-- /gen -->

### `auto_arima`

Finds good forecasting settings by itself, then forecasts.

The settings it chose are in the `fit` table, under `order`. With `seasonal` on, expect the search to take some time, around 15 seconds or more.

<!-- gen: node auto_arima -->
**Takes** `df` (table) · **Gives** `fit` (table), `forecast` (table), `residuals` (table), `model` (fitted model)

<details>
<summary>All 12 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The series to forecast, with rows already in time order. |
| `max_p` | `5` | Largest `p` to try. |
| `max_d` | `2` | Largest `d` allowed. |
| `max_q` | `5` | Largest `q` to try. |
| `seasonal` | off | Add a repeating pattern, such as a yearly cycle. |
| `max_P` | `2` | Largest seasonal `P` to try. *Shown when `seasonal` is on.* |
| `max_Q` | `2` | Largest seasonal `Q` to try. *Shown when `seasonal` is on.* |
| `seasonal_periods` | `12` | Length of the cycle in rows: 12 for monthly data with a yearly cycle, 7 for daily data with a weekly one. *Shown when `seasonal` is on.* |
| `trend` | `c` | The built-in trend. `n`: none. `c`: a constant level. `t`: a straight slope. `ct`: both. |
| `information_criterion` | `aic` | How models are compared. `bic` prefers simpler ones than `aic`. |
| `forecast_periods` | `10` | How many steps ahead to predict, in the spacing of your data (months, days…). |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. |

</details>
<!-- /gen -->

### `var`

Models several series that influence one another, then forecasts them together.

For example inflation, unemployment and growth. Series that keep rising should first be turned into changes with [`diff`](transform.md#diff); check with the `adf` test of [`timeseries_test`](#timeseries_test). See how a shock spreads with [`irf_plot`](grapher.md#irf_plot).

<!-- gen: node var -->
**Takes** `df` (table) · **Gives** `coeffs` (table), `residuals` (table), `forecast` (table), `model` (fitted model)

<details>
<summary>All 11 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `method` | `var` | `var` for series that are stable over time; `vecm` for series that drift but stay tied together. |
| `datetime_column` | *blank* | The date column. Blank keeps the rows in their current order. |
| `variables` | *blank* | The series to model together. Tick at least two. |
| `lags` | `1` | How many steps back each series looks. With `optimize_lag`, the most it may try. |
| `optimize_lag` | off | Try every number of steps up to `lags` and keep the best. |
| `ic` | `aic` | How the number of steps is judged. `bic` prefers fewer than `aic`. Choices: `aic`, `bic`, `hqic`, `fpe`. *Shown when `optimize_lag` is on.* |
| `trend` | `c` | The built-in trend. `n`: none. `c`: a constant level. `ct`: level and slope. `ctt`: adds a curve. *Shown when `method` is `var`.* |
| `deterministic` | `ci` | Advanced: constants (`ci`, `co`) and slopes (`li`, `lo`), inside or outside the long-run relation. `n`: none. *Shown when `method` is `vecm`.* |
| `coint_rank` | `1` | How many long-run relations tie the series together. *Shown when `method` is `vecm`.* |
| `forecast_periods` | `10` | How many steps ahead to predict, in the spacing of your data (months, days…). |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. |

</details>
<!-- /gen -->

### `seasonal_decompose`

Splits a series into its trend, its repeating pattern and the rest.

`seasonally_adjusted` is the series without its pattern: use it to see whether December was really good, or just December.

<!-- gen: node seasonal_decompose -->
**Takes** `df` (table) · **Gives** `components` (table)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The series to split, with rows already in time order. |
| `method` | `stl` | `stl` adapts when the pattern slowly changes; `classical` uses moving averages. |
| `period` | `12` | Length of the cycle in rows: 12 for monthly data with a yearly cycle, 7 for daily data with a weekly one. |
| `model` | `additive` | `additive` when the pattern keeps the same size; `multiplicative` when it grows with the series. *Shown when `method` is `classical`.* |
| `two_sided` | on | Average over the past and the future. Off uses the past only. *Shown when `method` is `classical`.* |
| `extrapolate_trend` | `0` | Extend the trend at both ends using this many points. `0` leaves the ends blank. *Shown when `method` is `classical`.* |
| `stl_seasonal` | `7` | How slowly the pattern may change: an odd number, 7 or more. Larger is steadier. *Shown when `method` is `stl`.* |
| `stl_trend` | `0` | How smooth the trend is: an odd number above `period`. `0` chooses for you. *Shown when `method` is `stl`.* |
| `robust` | off | Ignore extreme values when splitting. *Shown when `method` is `stl`.* |

</details>
<!-- /gen -->

## Tests

### `association_test`

Tests whether two text columns are linked.

For example, do smokers and non-smokers come on different days? `pvalue` says whether there is a link, `cramers_v` how strong it is, from 0 (none) to 1 (total).

<!-- gen: node association_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column_a` | *you choose* | The first column. |
| `column_b` | *you choose* | The second column. |
| `test` | `chi_square` | `chi_square` is standard, `g_test` a close variant, `fisher_exact` is for small counts in a 2×2 table. |
| `yates_correction` | on | A caution applied to 2×2 tables. Leave on. *Shown when `test` is `chi_square`.* |

</details>
<!-- /gen -->

### `correlation_test`

Tests whether two numeric columns move together.

`statistic` is the correlation, from -1 to 1. Near 0 means no link of the kind tested. Always look at a scatter chart too. And remember that a link is not a cause: ice cream sales and drownings both rise in summer.

<!-- gen: node correlation_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column_a` | *you choose* | The first column. |
| `column_b` | *you choose* | The second column. |
| `test` | `pearson` | `pearson`: straight-line link. `spearman` and `kendall`: any link that keeps rising or falling. `point_biserial`: a 0/1 column against a numeric one. |
| `alternative` | `two-sided` | What you are looking for. `two-sided`: any difference. `less` or `greater`: a difference in that direction only, decided before looking at the data. |

</details>
<!-- /gen -->

### `independent_samples_test`

Tests whether a number differs between groups.

For example, do dinners cost more than lunches? `welch_t` is a good default for two groups and `anova` for more. If the data is very lopsided, use `mann_whitney` or `kruskal`. When `anova` finds a difference, it does not say between which groups. See the [comparison tutorial](../guide/tutorials/3-compare-groups.md).

<!-- gen: node independent_samples_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `value_column` | *you choose* | The numeric column to use. |
| `group_column` | *you choose* | The column that says which group each row belongs to. |
| `test` | `t_test` | Two groups: `t_test` (averages, similar spread), `welch_t` (averages, different spread), `mann_whitney`, `ranksums` and `brunner_munzel` (ranks, for skewed data), `ks_2samp` (the whole shape). Two or more groups: `anova` (averages), `kruskal` (ranks), `median_test` (medians). |
| `alternative` | `two-sided` | What you are looking for. `two-sided`: any difference. `less` or `greater`: a difference in that direction only, decided before looking at the data. |

</details>
<!-- /gen -->

### `normality_test`

Tests whether a column follows the bell-shaped curve.

Careful, it works backwards: a `pvalue` **below** 0.05 means the data is **not** bell-shaped. With many rows, it flags differences too small to matter, so look at a [`histogram_plot`](grapher.md#histogram_plot) too.

<!-- gen: node normality_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The numeric column to use. |
| `test` | `shapiro` | `shapiro` suits up to a few thousand rows; `dagostino_k2` and `jarque_bera` look at lopsidedness and tails; `anderson_darling` is strict about the tails; `ks_normal` is the least sensitive. |

</details>
<!-- /gen -->

### `one_sample_test`

Tests whether a column's average differs from a given value.

For example, is the average tip really 3 dollars? Put 3 in `popmean`.

<!-- gen: node one_sample_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The numeric column to use. |
| `test` | `t_test` | `t_test` compares the average; `wilcoxon` works on ranks and suits skewed data. |
| `popmean` | `0` | The value to compare with. |
| `alternative` | `two-sided` | What you are looking for. `two-sided`: any difference. `less` or `greater`: a difference in that direction only, decided before looking at the data. |

</details>
<!-- /gen -->

### `paired_test`

Compares two measurements made on the same rows.

For example, before and after a treatment, for each patient. For two separate groups of people, use [`independent_samples_test`](#independent_samples_test).

<!-- gen: node paired_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column_a` | *you choose* | The first column. |
| `column_b` | *you choose* | The second column. |
| `test` | `t_test` | `t_test` compares the average difference; `wilcoxon` works on ranks and suits skewed data. |
| `alternative` | `two-sided` | What you are looking for. `two-sided`: any difference. `less` or `greater`: a difference in that direction only, decided before looking at the data. |

</details>
<!-- /gen -->

### `resampling_test`

Tests by redrawing the data thousands of times, with few assumptions.

A good choice for small or unusual data. Use a `bootstrap` test to get an interval around an average or a median.

<!-- gen: node resampling_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `test` | `permutation_mean_diff` | `permutation_mean_diff` compares two groups by shuffling the labels; `bootstrap_mean_ci` and `bootstrap_median_ci` give an interval around the average or the median. |
| `value_column` | *you choose* | The numeric column to use. |
| `group_column` | *blank* | The column that says which group each row belongs to. *Shown when `test` is `permutation_mean_diff`.* |
| `n_resamples` | `9999` | How many times to redraw the data. More is slower and steadier. |
| `confidence_level` | `0.95` | How sure the interval should be. `0.95` means a 95% interval; higher makes it wider. *Shown when `test` is not `permutation_mean_diff`.* |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `timeseries_test`

Checks a series before you model it.

With `adf` or `kpss`, read the `stationary` column: *False* means the series drifts, and needs a [`diff`](transform.md#diff). With `ljung_box`, a p-value below 0.05 means values depend on earlier ones. `durbin_watson` gives no p-value: 2 means no link with the previous row, below 1 a strong one.

<!-- gen: node timeseries_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `column` | *you choose* | The numeric column to use. |
| `test` | `adf` | `adf` and `kpss`: is the series stable over time? `ljung_box` and `durbin_watson`: do values depend on earlier ones? `granger`: does a second series help predict this one? |
| `column_b` | *blank* | The series that might help predict the first. *Shown when `test` is `granger`.* |
| `max_lag` | `10` | How many steps back to look. *Shown when `test` is not `durbin_watson`.* |
| `adf_regression` | `c` | What is allowed under the test: `c` a level, `ct` a level and slope, `ctt` adds a curve, `n` nothing. *Shown when `test` is `adf`.* |
| `kpss_regression` | `c` | Test for stability around a level (`c`) or around a slope (`ct`). *Shown when `test` is `kpss`.* |

</details>
<!-- /gen -->

### `var_test`

Checks a `var` model, or asks whether one series helps predict another.

Wire in the `model` output of [`var`](#var). The `conclusion` column gives the answer: *reject H_0* means yes for the two causality tests, and that something is wrong for `normality` and `whiteness`. "Causality" here only means *helps predict*.

<!-- gen: node var_test -->
**Takes** `model` (fitted model) · **Gives** `df` (table)

<details>
<summary>All 6 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `test` | `granger_causality` | `granger_causality`: do some series help predict others? `instantaneous_causality`: do they move together in the same period? `normality`: are the errors bell-shaped? `whiteness`: is any pattern left in the errors? |
| `causing` | *blank* | The series that might do the influencing. *Shown when `test` is `granger_causality` or `instantaneous_causality`.* |
| `caused` | *blank* | The series that might be influenced. *Shown when `test` is `granger_causality`.* |
| `whiteness_lags` | `12` | How many steps back to look for a leftover pattern. *Shown when `test` is `whiteness`.* |
| `adjusted` | off | Use the version suited to small samples. *Shown when `test` is `whiteness`.* |
| `signif` | `0.05` | The limit below which the result counts as significant. |

</details>
<!-- /gen -->

### `variance_test`

Tests whether groups are equally spread out.

If `pvalue` is below 0.05, the spreads differ: use `welch_t` rather than `t_test` to compare the averages.

<!-- gen: node variance_test -->
**Takes** `df` (table) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `value_column` | *you choose* | The numeric column to use. |
| `group_column` | *you choose* | The column that says which group each row belongs to. |
| `test` | `levene` | `levene` copes with skewed data; `bartlett` assumes bell-shaped data; `fligner` works on ranks. |
| `center` | `median` | What the spread is measured around. `median` is the safest. Choices: `median`, `mean`, `trimmed`. *Shown when `test` is not `bartlett`.* |

</details>
<!-- /gen -->
