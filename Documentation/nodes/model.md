# Model nodes

A Model node (green) learns from your data. It can predict a category, predict a number, or find groups nobody has labelled.

**Which one?**

| I want to… | Start with | Then try |
|---|---|---|
| predict a category (yes/no, species) | [`logistic_regression_fit`](#logistic_regression_fit) | [`random_forest_fit`](#random_forest_fit) |
| predict a number (price, weight) | [`linear_regression_fit`](#linear_regression_fit) | [`random_forest_fit`](#random_forest_fit) |
| find groups in unlabelled data | [`kmeans_fit`](#kmeans_fit) | [`hdbscan_fit`](#hdbscan_fit) |
| write my own equation | [`structural_model`](#structural_model) | |
| know which columns matter, with p-values | [`regression`](statistics.md#regression) in Statistics | |

## How a prediction is built

Every prediction follows the same path:

1. **Prepare.** Remove gaps with [`drop_na`](transform.md#drop_na), and turn text into numbers with [`one_hot_encode`](transform.md#one_hot_encode). Models accept numbers only.
2. **Split.** [`train_test_split`](transform.md#train_test_split) keeps some rows aside.
3. **Learn.** Wire `X_train` and `y_train` into a model node.
4. **Check.** Wire the model with `X_test` and `y_test` into [`model_scores`](#model_scores).
5. **Use.** Wire the model and a new table into [`predict`](#predict).

The [prediction tutorial](../guide/tutorials/4-predict.md) does all of this step by step.

**Overfitting** is the main trap. A model can memorise its training rows and then fail on new ones. That is why only the score on the *test* rows counts.

<!-- gen: index -->
**[Using a trained model](#using-a-trained-model)**

| Node | In one line |
|---|---|
| [`predict`](#predict) | Adds a model's predictions to a table as a new column. |
| [`model_coeffs`](#model_coeffs) | Shows how much each column counts in the model. |
| [`model_scores`](#model_scores) | Measures how good a model is, on rows it has never seen. |
| [`residuals`](#residuals) | Lists the error made on each row, for a model that predicts numbers. |
| [`optim_diagnostic`](#optim_diagnostic) | Summarises an automatic tuning run in one row: the best score and the best settings. |
| [`optim_scores`](#optim_scores) | Lists every combination tried during automatic tuning, with its scores. |

**[Predicting: simple models](#predicting-simple-models)**

| Node | In one line |
|---|---|
| [`linear_regression_fit`](#linear_regression_fit) | Predicts a number as a weighted sum of the columns. |
| [`logistic_regression_fit`](#logistic_regression_fit) | Predicts a category, with a probability for each. |
| [`ridge_fit`](#ridge_fit) | Linear regression that keeps coefficients small. |
| [`lasso_fit`](#lasso_fit) | Linear regression that drops useless columns. |
| [`elastic_net_fit`](#elastic_net_fit) | A mix of `ridge_fit` and `lasso_fit`. |

**[Predicting: other models](#predicting-other-models)**

| Node | In one line |
|---|---|
| [`decision_tree_fit`](#decision_tree_fit) | Predicts by asking a series of yes/no questions. |
| [`random_forest_fit`](#random_forest_fit) | Combines the answers of many decision trees. |
| [`gradient_boosting_fit`](#gradient_boosting_fit) | Builds trees one after another, each correcting the last. |
| [`adaboost_fit`](#adaboost_fit) | Builds simple trees one after another, focusing on the rows that were wrong. |
| [`svm_fit`](#svm_fit) | Finds the widest possible gap between categories. |
| [`knn_fit`](#knn_fit) | Predicts from the most similar rows. |
| [`naive_bayes_fit`](#naive_bayes_fit) | Predicts a category from simple averages. Very fast. |

**[Writing your own equations](#writing-your-own-equations)**

| Node | In one line |
|---|---|
| [`structural_model`](#structural_model) | Holds a model written as equations, such as `y = a + b*x + e`. |
| [`structural_map`](#structural_map) | Says which symbols are columns; the others are the numbers to estimate. |
| [`structural_estimate`](#structural_estimate) | Finds the values that make your equations fit the data best. |

**[Finding groups](#finding-groups)**

| Node | In one line |
|---|---|
| [`kmeans_fit`](#kmeans_fit) | Splits rows into a number of groups you choose. |
| [`minibatch_kmeans_fit`](#minibatch_kmeans_fit) | A faster `kmeans_fit` for very large tables. |
| [`gaussian_mixture_fit`](#gaussian_mixture_fit) | Splits rows into oval groups that may overlap. |
| [`dbscan_fit`](#dbscan_fit) | Finds dense areas and marks isolated rows as noise. |
| [`hdbscan_fit`](#hdbscan_fit) | Like `dbscan_fit`, without having to choose a distance. |
| [`agglomerative_clustering_fit`](#agglomerative_clustering_fit) | Builds groups by merging the closest rows step by step. |
| [`spectral_clustering_fit`](#spectral_clustering_fit) | Finds groups linked like chains or rings, which `kmeans_fit` would cut in pieces. |
<!-- /gen -->

## Using a trained model

### `predict`

Adds a model's predictions to a table as a new column.

The table needs the same columns the model learned from; extra ones are ignored. For a category, turn on `probabilities` to see how sure the model is: 0.51 and 0.99 are very different answers.

<!-- gen: node predict -->
**Takes** `df` (table), `model` (fitted model) · **Gives** `df` (table)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `prediction_column` | `prediction` | Name of the new column holding the predictions. |
| `keep_features` | on | Keep the original columns next to the prediction. |
| `probabilities` | off | Also add, for each category, how likely the model thinks it is. |
| `proba_prefix` | `proba_` | Start of the names of the probability columns. |

</details>
<!-- /gen -->

### `model_coeffs`

Shows how much each column counts in the model.

**For linear models**, a coefficient is the change in the prediction when that column goes up by 1 and the others stay still. They are only comparable with each other if the columns share a scale, so put a [`scaler`](transform.md#scaler) before the model.

**For tree models**, it is an importance between 0 and 1; they add up to 1. It says how useful the column was, not in which direction.

<!-- gen: node model_coeffs -->
**Takes** `model` (fitted model) · **Gives** `df` (table)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `include_intercept` | on | Add a row for the starting value (linear models). |
| `sort_by_magnitude` | off | Put the most influential columns first. |

</details>
<!-- /gen -->

### `model_scores`

Measures how good a model is, on rows it has never seen.

Wire in `X_test` and `y_test`, never the training rows. The right scores are chosen for you:

| Predicting a category | Reads as |
|---|---|
| `accuracy` | Share of right answers. Misleading if one category is rare. |
| `balanced_accuracy` | The same, with every category counting equally. |
| `precision` | Of the rows called *yes*, how many really were. |
| `recall` | Of the real *yes* rows, how many were found. |
| `f1` | A balance of the last two. |
| `roc_auc` | 0.5 is guessing, 1 is perfect. |

| Predicting a number | Reads as |
|---|---|
| `r2` | Share of the variation explained. 1 is perfect, 0 is no better than the average. |
| `mae` | Typical error, in the units of what you predict. |
| `rmse` | The same, with large errors counting more. |

**Which category is *yes*?** With two categories, it is the last one in alphabetical or numerical order: *Male* rather than *Female*, 1 rather than 0.

<!-- gen: node model_scores -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `df` (table)

<details>
<summary>All 3 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `classification_metrics` | `accuracy`, `f1` | Scores for a model that predicts categories. Choices: `accuracy`, `balanced_accuracy`, `precision`, `recall`, `f1`, `roc_auc`, `log_loss`, `matthews_corrcoef`, `cohen_kappa`. |
| `regression_metrics` | `r2`, `mae`, `rmse` | Scores for a model that predicts numbers. Choices: `r2`, `mae`, `mse`, `rmse`, `mape`, `median_absolute_error`, `explained_variance`, `max_error`. |
| `average` | `macro` | With three categories or more, how the per-category scores are combined. `macro` counts each category equally, `weighted` by its size, `micro` counts each row equally. |

</details>
<!-- /gen -->

### `residuals`

Lists the error made on each row, for a model that predicts numbers.

The residual is the real value minus the predicted one. Sort by it to find the rows the model gets most wrong, which often reveals a data error or a missing column.

<!-- gen: node residuals -->
**Takes** `model` (fitted model), `X` (table), `y` (single column) · **Gives** `df` (table)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardized` | on | Also add the error divided by its typical size. Beyond 3 or below -3 is unusual. |

</details>
<!-- /gen -->

### `optim_diagnostic`

Summarises an automatic tuning run in one row: the best score and the best settings.

<!-- gen: node optim_diagnostic -->
**Takes** `optim` (search log) · **Gives** `df` (table)

*No settings: wire it in and it works.*
<!-- /gen -->

### `optim_scores`

Lists every combination tried during automatic tuning, with its scores.

If `train_score` is far above `test_score`, that combination memorised its training rows.

<!-- gen: node optim_scores -->
**Takes** `optim` (search log) · **Gives** `df` (table)

*No settings: wire it in and it works.*
<!-- /gen -->

## Predicting: simple models

### `linear_regression_fit`

Predicts a number as a weighted sum of the columns.

The best first model for a number. It is fast, and every coefficient can be explained. It only captures straight-line effects.

<!-- gen: node linear_regression_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 4 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `fit_intercept` | on | Let the line start anywhere rather than forcing it through zero. Leave on in nearly every case. |
| `copy_X` | on | Work on a copy of the data. Leave on. |
| `positive` | off | Force every coefficient to be zero or more. |
| `n_jobs` | `0` | How many processor cores to use. `0` uses one, `-1` uses them all. Has no effect in the downloaded app, which uses one. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `logistic_regression_fit`

Predicts a category, with a probability for each.

The best first model for a category, despite its name. If the node says it did not converge, put a [`scaler`](transform.md#scaler) before it or raise `max_iter`.

<!-- gen: node logistic_regression_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `C` | `1` | How freely the model may follow the data. Lower simplifies more. |
| `l1_ratio` | `0` | The kind of simplification. `0` shrinks coefficients; `1` can set some to zero; in between mixes both. Anything above `0` needs the `saga` solver (or `liblinear`, for `1` with two categories). |
| `fit_intercept` | on | Let the line start anywhere rather than forcing it through zero. Leave on in nearly every case. |
| `class_weight` | `none` | `balanced` gives rare categories more weight. Try it when one category is much more common than the others. Choices: `none`, `balanced`. |
| `solver` | `lbfgs` | Advanced: the calculation method. `lbfgs` suits most data. Choices: `lbfgs`, `liblinear`, `newton-cg`, `newton-cholesky`, `sag`, `saga`. |
| `max_iter` | `100` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `n_jobs` | `0` | How many processor cores to use. `0` uses one, `-1` uses them all. Has no effect in the downloaded app, which uses one. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `ridge_fit`

Linear regression that keeps coefficients small.

Use it when you have many columns, or columns that say nearly the same thing. Set `task` to `classifier` for a category.

<!-- gen: node ridge_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 10 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `regressor` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `alpha` | `1` | Strength of the simplification. Higher shrinks the coefficients more. |
| `fit_intercept` | on | Let the line start anywhere rather than forcing it through zero. Leave on in nearly every case. |
| `copy_X` | on | Work on a copy of the data. Leave on. |
| `max_iter` | `0` | Most rounds of calculation, for the solvers that use them. `0` lets the solver decide. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `solver` | `auto` | Advanced: the calculation method. `auto` picks one for your data. Choices: `auto`, `svd`, `cholesky`, `lsqr`, `sparse_cg`, `sag`, `saga`, `lbfgs`. |
| `positive` | off | Force every coefficient to be zero or more. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `class_weight` | `none` | `balanced` gives rare categories more weight. Try it when one category is much more common than the others. Choices: `none`, `balanced`. *Shown when `task` is `classifier`.* |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `lasso_fit`

Linear regression that drops useless columns.

It sets some coefficients to exactly zero, which makes it a good way to find the few columns that matter. Put a [`scaler`](transform.md#scaler) before it.

<!-- gen: node lasso_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 10 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `alpha` | `1` | Strength of the simplification. Higher sets more coefficients to exactly zero. |
| `fit_intercept` | on | Let the line start anywhere rather than forcing it through zero. Leave on in nearly every case. |
| `precompute` | off | Advanced: prepare a table in advance to speed up many-row data. Does not change the result. |
| `copy_X` | on | Work on a copy of the data. Leave on. |
| `max_iter` | `1000` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `warm_start` | off | Advanced: reuse the previous solution as a starting point. No effect in a pipeline. |
| `positive` | off | Force every coefficient to be zero or more. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `selection` | `cyclic` | Advanced: the order in which coefficients are updated. `random` can be faster with many columns. Choices: `cyclic`, `random`. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `elastic_net_fit`

A mix of `ridge_fit` and `lasso_fit`.

<!-- gen: node elastic_net_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 11 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `alpha` | `1` | Strength of the simplification. `0` is plain linear regression; higher shrinks coefficients more. |
| `l1_ratio` | `0.5` | The mix: `0` behaves like `ridge_fit`, `1` like `lasso_fit`. |
| `fit_intercept` | on | Let the line start anywhere rather than forcing it through zero. Leave on in nearly every case. |
| `precompute` | off | Advanced: prepare a table in advance to speed up many-row data. Does not change the result. |
| `max_iter` | `1000` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `copy_X` | on | Work on a copy of the data. Leave on. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `warm_start` | off | Advanced: reuse the previous solution as a starting point. No effect in a pipeline. |
| `positive` | off | Force every coefficient to be zero or more. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `selection` | `cyclic` | Advanced: the order in which coefficients are updated. `random` can be faster with many columns. Choices: `cyclic`, `random`. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

## Predicting: other models

### `decision_tree_fit`

Predicts by asking a series of yes/no questions.

Easy to picture, but a single tree memorises easily. Set `max_depth` between 3 and 6, or use a forest.

<!-- gen: node decision_tree_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 14 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `classifier_criterion` | `gini` | How the quality of a split is measured. The choices usually give similar trees. Choices: `gini`, `entropy`, `log_loss`. *Shown when `task` is `classifier`.* |
| `regressor_criterion` | `squared_error` | How the error of a split is measured. `squared_error` is standard; `absolute_error` is less swayed by extreme values but slow; `poisson` suits counts. Choices: `squared_error`, `friedman_mse`, `absolute_error`, `poisson`. *Shown when `task` is `regressor`.* |
| `splitter` | `best` | `best` looks for the best split; `random` picks among random ones. |
| `max_depth` | `0` | Most questions a tree may ask in a row. `0` means no limit. Lower it if the model does well on training data but badly on test data. |
| `min_samples_split` | `2` | Fewest rows a branch needs before it may split again. Higher gives a simpler tree. |
| `min_samples_leaf` | `1` | Fewest rows allowed at the end of a branch. Higher gives a simpler, steadier tree. |
| `min_weight_fraction_leaf` | `0` | Advanced: like `min_samples_leaf`, as a share of all the rows. |
| `max_features` | `none` | How many columns are considered at each split. `none` uses all, `sqrt` the square root of their number, `log2` its logarithm. |
| `max_leaf_nodes` | `0` | Most final branches in a tree. `0` means no limit. |
| `min_impurity_decrease` | `0` | Advanced: split only when it improves the tree by at least this much. |
| `ccp_alpha` | `0` | Prunes weak branches afterwards. `0` prunes nothing; higher gives a smaller tree. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `class_weight` | `none` | `balanced` gives rare categories more weight. Try it when one category is much more common than the others. Choices: `none`, `balanced`. *Shown when `task` is `classifier`.* |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `random_forest_fit`

Combines the answers of many decision trees.

The best all-rounder: good results with the default settings, no scaling needed. Check `task` first: `classifier` for a category, `regressor` for a number.

<!-- gen: node random_forest_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 17 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `n_estimators` | `100` | How many trees to build. More is slower and steadier. |
| `classifier_criterion` | `gini` | How the quality of a split is measured. The choices usually give similar trees. Choices: `gini`, `entropy`, `log_loss`. *Shown when `task` is `classifier`.* |
| `regressor_criterion` | `squared_error` | How the error of a split is measured. `squared_error` is standard; `absolute_error` is less swayed by extreme values but slow; `poisson` suits counts. Choices: `squared_error`, `absolute_error`, `friedman_mse`, `poisson`. *Shown when `task` is `regressor`.* |
| `max_depth` | `0` | Most questions a tree may ask in a row. `0` means no limit. Lower it if the model does well on training data but badly on test data. |
| `min_samples_split` | `2` | Fewest rows a branch needs before it may split again. Higher gives a simpler tree. |
| `min_samples_leaf` | `1` | Fewest rows allowed at the end of a branch. Higher gives a simpler, steadier tree. |
| `max_features` | `sqrt` | How many columns are considered at each split. `none` uses all, `sqrt` the square root of their number, `log2` its logarithm. |
| `max_leaf_nodes` | `0` | Most final branches in a tree. `0` means no limit. |
| `min_impurity_decrease` | `0` | Advanced: split only when it improves the tree by at least this much. |
| `bootstrap` | on | Show each tree a random draw of the rows. This is what makes a forest steadier than one tree. |
| `oob_score` | off | Advanced: also score each tree on the rows it did not see. Kept inside the model, not shown in a table. |
| `ccp_alpha` | `0` | Prunes weak branches afterwards. `0` prunes nothing; higher gives a smaller tree. |
| `n_jobs` | `0` | How many processor cores to use. `0` uses one, `-1` uses them all. Has no effect in the downloaded app, which uses one. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |
| `warm_start` | off | Advanced: reuse the previous solution as a starting point. No effect in a pipeline. |
| `class_weight` | `none` | `balanced` gives rare categories more weight. Try it when one category is much more common than the others. Choices: `none`, `balanced`, `balanced_subsample`. *Shown when `task` is `classifier`.* |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `gradient_boosting_fit`

Builds trees one after another, each correcting the last.

Often the most accurate on tables, but it needs more care than a forest. Start with the defaults, then lower `learning_rate` while raising `n_estimators`.

<!-- gen: node gradient_boosting_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 17 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `classifier_loss` | `log_loss` | What is minimised. `log_loss` is standard; `exponential` works for two categories only. *Shown when `task` is `classifier`.* |
| `regressor_loss` | `squared_error` | What is minimised. `squared_error` is standard; `absolute_error` and `huber` resist extreme values; `quantile` predicts a high value rather than the average. *Shown when `task` is `regressor`.* |
| `learning_rate` | `0.1` | How much each new tree corrects the previous ones. Lower needs more trees and often predicts better. |
| `n_estimators` | `100` | How many trees to build. More is slower and steadier. |
| `subsample` | `1` | Share of the rows each tree sees. Below 1 adds some randomness, which can prevent overfitting. |
| `criterion` | `friedman_mse` | Advanced: how the quality of a split is measured. Choices: `friedman_mse`, `squared_error`. |
| `min_samples_split` | `2` | Fewest rows a branch needs before it may split again. Higher gives a simpler tree. |
| `min_samples_leaf` | `1` | Fewest rows allowed at the end of a branch. Higher gives a simpler, steadier tree. |
| `max_depth` | `3` | Most questions each tree may ask in a row. Small values (2 to 5) work best here. |
| `max_features` | `none` | How many columns are considered at each split. `none` uses all, `sqrt` the square root of their number, `log2` its logarithm. |
| `min_impurity_decrease` | `0` | Advanced: split only when it improves the tree by at least this much. |
| `validation_fraction` | `0.1` | Share of the training rows kept aside to decide when to stop early. Used only with `n_iter_no_change`. |
| `n_iter_no_change` | `0` | Stop after this many trees without improvement. `0` builds every tree. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `ccp_alpha` | `0` | Prunes weak branches afterwards. `0` prunes nothing; higher gives a smaller tree. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `adaboost_fit`

Builds simple trees one after another, focusing on the rows that were wrong.

<!-- gen: node adaboost_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `n_estimators` | `50` | How many trees to build. More is slower and steadier. |
| `learning_rate` | `1` | How much each new tree counts. Lower needs more trees. |
| `regressor_loss` | `linear` | How strongly large errors are weighted: `linear`, `square` or `exponential`, from mildest to strongest. *Shown when `task` is `regressor`.* |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `svm_fit`

Finds the widest possible gap between categories.

Good on small to medium tables. It measures distances, so always put a [`scaler`](transform.md#scaler) before it. Slow beyond a few tens of thousands of rows.

<!-- gen: node svm_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 12 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `C` | `1` | How hard the model tries to get every training row right. Higher follows the data more closely. |
| `kernel` | `rbf` | Shape of the boundary. `rbf` bends freely, `linear` is straight, `poly` is a curve of a given degree, `sigmoid` is S-shaped. |
| `degree` | `3` | Degree of the curve, used by the `poly` kernel. |
| `gamma` | `scale` | How far each row's influence reaches. `scale` adapts to your data. Choices: `scale`, `auto`. |
| `coef0` | `0` | Advanced: a constant used by the `poly` and `sigmoid` kernels. |
| `shrinking` | on | Advanced: a speed-up. Leave on. |
| `tol` | `0.001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `max_iter` | `-1` | Most rounds of calculation. `-1` means no limit. |
| `epsilon` | `0.1` | Errors smaller than this are ignored, in the units of your target. *Shown when `task` is `regressor`.* |
| `class_weight` | `none` | `balanced` gives rare categories more weight. Try it when one category is much more common than the others. Choices: `none`, `balanced`. *Shown when `task` is `classifier`.* |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `knn_fit`

Predicts from the most similar rows.

Simple to explain: "the five most similar customers did this". It needs a [`scaler`](transform.md#scaler) before it.

<!-- gen: node knn_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `task` | `classifier` | `classifier` predicts a category (yes/no, species…); `regressor` predicts a number (price, weight…). |
| `n_neighbors` | `5` | How many nearest rows vote on the answer. Small follows every detail; large gives smoother answers. |
| `weights` | `uniform` | `uniform` gives each neighbour one vote; `distance` lets closer ones count more. |
| `algorithm` | `auto` | Advanced: how neighbours are searched for. Changes the speed, not the result. Choices: `auto`, `ball_tree`, `kd_tree`, `brute`. |
| `leaf_size` | `30` | Advanced: affects the speed of the search, not the result. |
| `p` | `2` | Used by the `minkowski` distance: `2` is straight-line distance, `1` adds up the difference on each column. |
| `metric` | `minkowski` | How distance between two rows is measured. `euclidean` is ordinary straight-line distance. Choices: `minkowski`, `euclidean`, `manhattan`, `chebyshev`, `cosine`. |
| `n_jobs` | `0` | How many processor cores to use. `0` uses one, `-1` uses them all. Has no effect in the downloaded app, which uses one. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

### `naive_bayes_fit`

Predicts a category from simple averages. Very fast.

A quick point of comparison: if a complex model does no better, the complexity is not worth it.

<!-- gen: node naive_bayes_fit -->
**Takes** `X_train` (table), `y_train` (single column), `X_test` (table, optional), `y_test` (single column, optional) · **Gives** `model` (fitted model), `optim` (search log, optional)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `var_smoothing` | `1e-09` | Advanced: a tiny amount added for numerical safety. |

Plus 5 [automatic tuning settings](#let-ruyso-tune-the-settings): `optimize`, `optimize_bounds`, `optimize_metric`, `optimize_method`, `optimize_n_trials`.

</details>
<!-- /gen -->

## Let Ruyso tune the settings

Every prediction node can look for its own best settings:

1. Wire `X_test` and `y_test` into the model node as well.
2. Turn on `optimize`.
3. In the table that appears, tick the settings to search and give each a lowest and a highest value. For a forest, `max_depth` from 2 to 15 is a good start.

The `model` output is then the best one found. Wire `optim` into [`optim_diagnostic`](#optim_diagnostic) to see which settings won.

**A word of caution:** the winner was chosen *because* it did well on the test rows, so its score there is a little flattering. For an honest figure, keep a third set of rows aside.

<!-- gen: group optimize -->
| Setting | Default | What it does |
|---|---|---|
| `optimize` | off | Try many combinations of settings and keep the best. Needs `X_test` and `y_test` wired in. |
| `optimize_bounds` | *blank* | The settings to search, each with a lowest and a highest value to try. Tick at least one. *Shown when `optimize` is on.* |
| `optimize_metric` | `accuracy` | The score to improve. One that does not suit the model is replaced by `accuracy` (categories) or `r2` (numbers). Choices: `accuracy`, `balanced_accuracy`, `precision`, `recall`, `f1`, `roc_auc`, `log_loss`, `matthews_corrcoef`, `cohen_kappa`, `r2`, `mae`, `mse`, `rmse`, `mape`, `median_absolute_error`, `explained_variance`, `max_error`. *Shown when `optimize` is on.* |
| `optimize_method` | `tpe` | How combinations are chosen. `tpe` learns from earlier tries and is a good default, `random` picks blindly, `cmaes` suits many numeric settings at once, `grid` tries evenly spaced values. *Shown when `optimize` is on.* |
| `optimize_n_trials` | `30` | How many combinations to try. More is slower and usually better. *Shown when `optimize` is on.* |
<!-- /gen -->

## Writing your own equations

These three nodes go together: write the equations, say which symbol is which column, then estimate the rest. Use them when theory tells you the shape of the relation. The [structural model tutorial](../guide/tutorials/8-structural-model.md) is the gentle way in.

### `structural_model`

Holds a model written as equations, such as `y = a + b*x + e`.

Adding this node opens the [Structural Model tab](../panels/structural.md), where equations are easier to write. One equation per line:

```
q = a1 + b1*p + c1*income + e1     # demand
p = a2 + b2*q + c2*cost + e2       # supply
```

- **`e`, `e1`, `eps`, `u`…** stand for the random part. There is at most one per equation, added on the right.
- **The left side can be a formula**: `log(y) = a + b*log(x) + e`.
- **You can use** `+ - * / ^`, the functions `exp`, `log`, `sqrt`, `abs`, `sin`, `cos`, `tanh`, and `lag(x, 1)` for the previous row's value.
- **Names** are free, except words Python reserves: write `lam`, not `lambda`.

<!-- gen: node structural_model -->
**Takes** nothing · **Gives** `model` (fitted model)

<details>
<summary>All 2 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `equations` | `y = alpha + beta*x + e` | The equations, one per line. Easier to write in the [Structural Model tab](../panels/structural.md). |
| `errors` | `normal` | How the random part behaves. `normal`: independent, bell-shaped. `normal_correlated`: the equations' errors may move together. `student_t`: allows extreme values. |

</details>
<!-- /gen -->

### `structural_map`

Says which symbols are columns; the others are the numbers to estimate.

The variables on the left of the equations are the ones being explained, one per equation. They may also appear on the right of another equation, as `p` and `q` do above. Such a system is solved as a whole, because estimating each equation alone would give biased answers.

<!-- gen: node structural_map -->
**Takes** `df` (table), `model` (fitted model) · **Gives** `model` (fitted model)

<details>
<summary>The only setting</summary>

| Setting | Default | What it does |
|---|---|---|
| `mapping` | *blank* | A row per symbol. Choose a column to make it data, or ‹parameter› to have it estimated. Blank uses the column of the same name if there is one, otherwise a parameter. |

</details>
<!-- /gen -->

### `structural_estimate`

Finds the values that make your equations fit the data best.

Start with `mle`. It is quick, and needs no prior knowledge. Choose a Bayesian method when you have an opinion about the parameters to include (a *prior*), or want the full range of plausible values.

| Output | What it holds |
|---|---|
| `params` | Each parameter: its estimate, its uncertainty, its interval |
| `status` | Whether the calculation went well. **Read `warnings` first.** |
| `residuals` | What each equation predicts for each row, and the error |
| `trace` | Every sampled value (Bayesian methods only) |
| `model` | The fitted model, ready for [`predict`](#predict) |

With a Bayesian method, check two columns of `params`: `r_hat` should be below 1.01 and `ess` above 100. If not, raise `draws` and `tune`.

<!-- gen: node structural_estimate -->
**Takes** `df` (table), `model` (fitted model) · **Gives** `params` (table), `status` (table), `residuals` (table), `trace` (table, optional), `model` (fitted model)

<details>
<summary>All 16 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `method` | `mle` | `mle`: the best-fitting values, no prior needed. `map_laplace`: a fast approximate Bayesian answer. `metropolis`, `ensemble`, `nuts`: full Bayesian sampling, of which `nuts` is the most efficient. |
| `priors` | *blank* | What you believe about each parameter before seeing the data: a distribution, its numbers and optional limits. Blank means no opinion. *Shown when `method` is not `mle`.* |
| `optimizer` | `L-BFGS-B` | How the best fit is searched for. `Nelder-Mead` is slower but copes with awkward models. Choices: `L-BFGS-B`, `Nelder-Mead`. |
| `n_starts` | `1` | Start from this many places and keep the best. Raise it if you doubt the result. *Shown when `method` is `mle` or `map_laplace`.* |
| `max_iter` | `1000` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. *Shown when `method` is `mle` or `map_laplace`.* |
| `chains` | `4` | How many independent samplers to run. At least 4, so they can be compared. *Shown when `method` is `metropolis` or `nuts`.* |
| `walkers` | `32` | How many samplers move together. Use at least twice the number of parameters. *Shown when `method` is `ensemble`.* |
| `draws` | `1000` | How many values to keep for each chain. More gives smoother estimates. *Shown when `method` is not `mle`.* |
| `tune` | `1000` | Warm-up steps, thrown away. *Shown when `method` is `metropolis` or `ensemble` or `nuts`.* |
| `thin` | `1` | Keep one value out of this many. *Shown when `method` is `metropolis` or `ensemble`.* |
| `target_accept` | `0.8` | Raise towards 0.95 if the status table reports divergences. Slower but safer. *Shown when `method` is `nuts`.* |
| `max_treedepth` | `10` | Advanced: longest path per step. *Shown when `method` is `nuts`.* |
| `stretch_a` | `2` | Advanced: size of the jumps. *Shown when `method` is `ensemble`.* |
| `point_estimate` | `mean` | Report the `mean` or the `median` of the sampled values. *Shown when `method` is `metropolis` or `ensemble` or `nuts`.* |
| `ci_level` | `0.95` | How sure the interval should be. `0.95` means 95%. |
| `seed` | `0` | Any number. The same number gives the same result. |

</details>
<!-- /gen -->

## Finding groups

These nodes look for groups of similar rows, with nothing to predict and no right answer to learn from. They use every numeric column, so first keep only the relevant ones with [`column_filter`](transform.md#column_filter).

The result is your table plus a `cluster` column. The numbers are only names: group 2 is not "more" than group 1. A row with an empty cell gets `-1`.

**Careful with `predict`:** the new rows need the same numeric columns as the first ones, with no gaps. Other columns are ignored. Only `kmeans_fit`, `minibatch_kmeans_fit` and `gaussian_mixture_fit` can place new rows.

### `kmeans_fit`

Splits rows into a number of groups you choose.

The usual first try. Try a few values of `n_clusters` and keep the one whose groups you can describe in words. It looks for round groups of similar size.

<!-- gen: node kmeans_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `n_clusters` | `8` | How many groups to make. |
| `init` | `k-means++` | How the first centres are picked. `k-means++` spreads them out and is the better choice. Choices: `k-means++`, `random`. |
| `n_init` | `10` | How many times to start over from different centres, keeping the best result. |
| `max_iter` | `300` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `tol` | `0.0001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `algorithm` | `lloyd` | Advanced: the calculation method. `elkan` can be faster when groups are well separated. Choices: `lloyd`, `elkan`. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `minibatch_kmeans_fit`

A faster `kmeans_fit` for very large tables.

<!-- gen: node minibatch_kmeans_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 10 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `n_clusters` | `8` | How many groups to make. |
| `init` | `k-means++` | How the first centres are picked. `k-means++` spreads them out and is the better choice. Choices: `k-means++`, `random`. |
| `n_init` | `3` | How many times to start over from different centres, keeping the best result. |
| `max_iter` | `100` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `batch_size` | `1024` | How many rows are used at a time. Larger is slower and more precise. |
| `tol` | `0` | Stop when the centres move less than this. `0` turns this rule off. |
| `max_no_improvement` | `10` | Stop after this many batches without improvement. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `gaussian_mixture_fit`

Splits rows into oval groups that may overlap.

Set `n_components`: the default of 1 puts every row in the same group.

<!-- gen: node gaussian_mixture_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 10 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `n_components` | `1` | How many groups to make. The default of 1 finds nothing, so set it. |
| `covariance_type` | `full` | Shape allowed for the groups. `full`: any ellipse, each its own. `tied`: one shared ellipse. `diag`: ellipses aligned with the axes. `spherical`: circles. |
| `tol` | `0.001` | How small an improvement must be before the calculation stops. Smaller is slower and more precise. |
| `reg_covar` | `1e-06` | Advanced: a tiny amount added for numerical safety. Raise it slightly if the fit fails. |
| `max_iter` | `100` | Most rounds of calculation before stopping. Raise it if the node says it did not converge. |
| `n_init` | `1` | How many times to start over from different centres, keeping the best result. |
| `init_params` | `kmeans` | How the starting groups are found. Choices: `kmeans`, `k-means++`, `random`, `random_from_data`. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->

### `dbscan_fit`

Finds dense areas and marks isolated rows as noise.

No need to choose the number of groups, and they can have any shape. Noise gets the number `-1`. The result depends heavily on `eps`.

<!-- gen: node dbscan_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `eps` | `0.5` | How close two rows must be to count as neighbours. The key setting: too small and everything is noise, too large and everything is one group. |
| `min_samples` | `5` | How many neighbours a row needs to start a group. Higher marks more rows as noise. |
| `metric` | `euclidean` | How distance between two rows is measured. `euclidean` is ordinary straight-line distance. Choices: `euclidean`, `manhattan`, `cosine`, `l1`, `l2`. |
| `algorithm` | `auto` | Advanced: how neighbours are searched for. Changes the speed, not the result. Choices: `auto`, `ball_tree`, `kd_tree`, `brute`. |
| `leaf_size` | `30` | Advanced: affects the speed of the search, not the result. |
| `n_jobs` | `0` | How many processor cores to use. `0` uses one, `-1` uses them all. Has no effect in the downloaded app, which uses one. |

</details>
<!-- /gen -->

### `hdbscan_fit`

Like `dbscan_fit`, without having to choose a distance.

A good choice when you do not know how many groups to expect. Set `min_cluster_size` to the smallest group that would interest you.

<!-- gen: node hdbscan_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 9 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `min_cluster_size` | `5` | Smallest number of rows that counts as a group. The main setting. |
| `min_samples` | `5` | How cautious to be. Higher marks more rows as noise. |
| `cluster_selection_epsilon` | `0` | Merge groups closer than this distance. `0` merges none. |
| `metric` | `euclidean` | How distance between two rows is measured. `euclidean` is ordinary straight-line distance. Choices: `euclidean`, `manhattan`, `cosine`, `l1`, `l2`. |
| `alpha` | `1` | Advanced: how readily groups are split. Leave at `1`. |
| `cluster_selection_method` | `eom` | `eom` prefers a few large groups; `leaf` prefers many small ones. |
| `copy_input` | on | Work on a copy of the data. Leave on. |

</details>
<!-- /gen -->

### `agglomerative_clustering_fit`

Builds groups by merging the closest rows step by step.

Suited to small tables, up to a few thousand rows.

<!-- gen: node agglomerative_clustering_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 5 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `n_clusters` | `2` | How many groups to make. |
| `metric` | `euclidean` | How distance between two rows is measured. `euclidean` is ordinary straight-line distance. Choices: `euclidean`, `manhattan`, `cosine`, `l1`, `l2`. |
| `linkage` | `ward` | How the distance between two groups is judged. `ward` makes compact groups of similar size and needs `euclidean`; `complete` uses the farthest rows, `average` the average, `single` the nearest. |

</details>
<!-- /gen -->

### `spectral_clustering_fit`

Finds groups linked like chains or rings, which `kmeans_fit` would cut in pieces.

Suited to small tables.

<!-- gen: node spectral_clustering_fit -->
**Takes** `df` (table) · **Gives** `df` (table), `model` (fitted model, optional)

<details>
<summary>All 8 settings</summary>

| Setting | Default | What it does |
|---|---|---|
| `standardize` | on | Put every column on the same scale first, so one measured in thousands does not outweigh one measured in units. Leave on unless your columns already share a unit. |
| `cluster_column` | `cluster` | Name of the new column holding each row's group number. |
| `n_clusters` | `8` | How many groups to make. |
| `affinity` | `rbf` | How similarity is measured. `rbf` fades with distance; `nearest_neighbors` links each row to its closest ones. |
| `n_neighbors` | `10` | How many neighbours to link, for `nearest_neighbors`. |
| `gamma` | `1` | How fast similarity fades with distance, for `rbf`. Higher makes tighter groups. |
| `assign_labels` | `kmeans` | Advanced: how the final groups are read off. Choices: `kmeans`, `discretize`, `cluster_qr`. |
| `random_state` | `0` | Any number. The same number gives the same random choices, so results can be repeated. |

</details>
<!-- /gen -->
