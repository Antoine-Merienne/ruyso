# Model nodes

Model nodes (green) fit machine-learning models with scikit-learn, estimate structural models you write as equations, and use a fitted model to predict, score or explain.

## Fitting models

**Model family.** Every fit node has the same shape: inputs
`X_train` (dataframe), `y_train` (array), optional `X_test`/`y_test`
(carried alongside, unused by a plain fit); outputs `model` — the
fitted scikit-learn estimator object — and `optim` (see below).
Evaluation is done downstream by `model_scores` / `residuals` / the
model plots. Supervised: `linear_regression_fit`,
`logistic_regression_fit`, `ridge_fit`, `lasso_fit`,
`elastic_net_fit`, `decision_tree_fit`, `random_forest_fit`,
`gradient_boosting_fit`, `adaboost_fit`, `svm_fit`, `knn_fit`,
`naive_bayes_fit`. Where an algorithm exists in both flavours the
node has a **`task`** dropdown (classifier / regressor) that selects
the estimator class; task-specific args (`class_weight`,
`classifier_criterion` vs `regressor_criterion`, `epsilon`, …) are
shown only for the matching task. The parameter forms expose every
constructor argument that maps onto an existing widget (int / float /
bool / dropdown); `nodes/models.py` `SklearnFitNode` filters the
chosen params against the estimator's signature and maps UI sentinels
back (`"none"` → `None`, `0` → `None` for `max_depth` / `n_jobs` /
`max_iter` / …). Clustering (unsupervised): `kmeans_fit`,
`minibatch_kmeans_fit`, `dbscan_fit`, `hdbscan_fit`,
`agglomerative_clustering_fit`, `spectral_clustering_fit`,
`gaussian_mixture_fit` — `SklearnClusterFitNode` is shaped like a
*transform*, not a fit: input `df` → output `df` with a `cluster`
label column appended (`-1` = noise for DBSCAN/HDBSCAN or a row with
missing numeric values), plus the fitted estimator on a secondary
optional `model` port. Every numeric column is used; a shared
`standardize` (default on) and a `cluster_column` name come from
`ClusterParams`. The `model` port's value differs: KMeans /
MiniBatchKMeans / GaussianMixture can `predict` new rows, the others
are transductive (their `model` just carries `labels_`, already in
the output `df`). The Micro type dropdown groups the whole `model`
macro type into *utilities* (the model-consuming nodes below), then
*supervised fits*, then *unsupervised fits* (the clustering nodes) —
separator lines between
each (`ui.micro_type_groups`).

## Hyperparameter optimization

Every supervised fit node's params also
carry a shared `optimize` toggle (`SklearnFitParams`). Ticked, its
section reveals `optimize_bounds` — a table of that node's own
numeric hyperparameters, each with a checkbox and a `[lo, hi]`
range — plus `optimize_metric`, an Optuna `optimize_method` (tpe /
random / cmaes / grid) and `optimize_n_trials`. `X_test`/`y_test`
become required inputs only when `optimize` is on: every trial
refits on `X_train`/`y_train` and is scored against them, and the
`model` output becomes the best trial's estimator. The `optim`
output (a plain dict; `None` when `optimize` is off) carries
`method` / `metric` / `direction` / `n_trials` / `best_value` /
`best_params` / a per-trial `trials` DataFrame (`train_score` +
`test_score` + the sampled values), for `optim_diagnostic` /
`optim_scores` to read.

## Using a fitted model

**Model-consuming nodes** (`model` macro type, `nodes/model_ops.py`).
All take a fitted `model` port; the evaluation ones also take the
`X` (dataframe) + `y` (array) that `train_test_split` produces.
`predict` — `df` + `model` → the df with a `prediction` column
appended (and, for a classifier, a `probabilities` toggle adds one
`proba_<class>` column each); features are aligned to the model's
`feature_names_in_` when present, else positionally. `model_coeffs`
— `model` → a tidy `feature` / value DataFrame (`coef_` +
`intercept` row, one value column per class for multiclass; falls
back to `feature_importances_` for trees / forests). `model_scores`
— `model` + `X` + `y` → a `metric` / `value` DataFrame; classification
and regression metrics (tickboxes, both always editable) with an
`average` for multiclass precision / recall / f1. Which set is
actually computed is detected from the model itself
(`sklearn.base.is_classifier`), not a separate toggle — the node
produces a sensible result with its defaults as soon as it is wired
up, whichever kind of model that is. `residuals`
— `model` + `X` + `y` → per-row `y_true` / `y_pred` / `residual`
(+ `std_residual`), regression only. `optim_diagnostic` — `optim` →
a one-row summary (method, metric, trial count, best score,
`best_<param>` per searched parameter). `optim_scores` — `optim` →
the per-trial `trials` DataFrame. All five DataFrame outputs are
browsable in the Table tab automatically.

## Structural models

Write a model as equations, say which symbol is which column, and
estimate the remaining parameters by maximum likelihood or Bayesian
sampling. Three nodes, wired in a chain:

| Node | Inputs | Outputs |
|---|---|---|
| `structural_model` | — | `model`: the parsed equations |
| `structural_map` | `df`, `model` | `model`: the equations with data roles decided |
| `structural_estimate` | `df`, `model` | `params`, `status`, `residuals`, `trace`, `model` |

`structural_map` uses its `df` only to offer the column names. The data
is read by `structural_estimate`, so one mapped model can be estimated on
a training split and again on the full table.

### Writing the equations

Adding a `structural_model` node opens the **Structural Model** tab
([panel page](../panels/structural.md)), where the equations are
written, one per line:

```
q = a1 + b1*p + c1*income + e1     # demand
p = a2 + b2*q + c2*cost + e2       # supply, written for the price
```

- **Error terms** are names matching `e`, `e1`, `e_demand`, `eps…` or
  `u…`. Each equation has at most one, added on the right-hand side. If
  one is left out, it is implied.
- **The left-hand side may be an expression**: `log(y) = a + b*log(x) + e`
  has a multiplicative error. Parameters may appear there too (a Box-Cox
  `(y^lam - 1)/lam = …`); the likelihood carries the matching Jacobian.
- `^` and `**` are powers. The functions are `exp`, `log`, `sqrt`, `abs`,
  `sin`, `cos` and `tanh`. `lag(x, k)` is `x` shifted down `k` rows, and
  the first `k` rows are dropped. `#` starts a comment.
- Any name is allowed except Python keywords (write `lam`, not `lambda`).
  `beta` and `gamma` are ordinary symbols.

`errors` (on `structural_model`) sets the error distribution:

| `errors` | Meaning | Noise parameters |
|---|---|---|
| `normal` | independent normal errors | one `sigma_<eq>` per equation |
| `normal_correlated` | jointly normal, any covariance | none: Σ is integrated out, reported as `sigma_*` / `corr_*` rows |
| `student_t` | independent, heavy-tailed | `sigma_<eq>` and `nu` |

### Mapping symbols to columns

`structural_map` lists every symbol with a dropdown of the input's
columns:
- **a column** makes the symbol data;
- **‹parameter›** makes it a parameter to estimate;
- **blank** means "the column of the same name if there is one,
  otherwise a parameter".

The variables on the left-hand sides are the **dependent (endogenous)
variables**, one per equation. When one also appears on the right of
another equation (`p` and `q` above), the system is *simultaneous*.
Estimation is then full-information maximum likelihood (FIML): it
accounts for that feedback, where least squares equation by equation is
biased. With correlated errors, choose `normal_correlated`.

### Estimating

`structural_estimate`'s `method`:

| `method` | What it does | Options |
|---|---|---|
| `mle` | maximum likelihood, Wald standard errors from the Hessian | `optimizer`, `n_starts`, `max_iter` |
| `map_laplace` | posterior mode plus a Gaussian approximation; near-instant | as `mle`, `draws` |
| `metropolis` | adaptive random-walk Metropolis, all chains in step | `chains`, `draws`, `tune`, `thin` |
| `ensemble` | affine-invariant ensemble sampler (emcee's algorithm); no gradients needed | `walkers`, `draws`, `tune`, `thin`, `stretch_a` |
| `nuts` | No-U-Turn sampler; the most efficient per draw | `chains`, `draws`, `tune`, `target_accept`, `max_treedepth` |

Every method first finds the optimum. The samplers then start there,
using its curvature as their proposal or metric, so `tune` can stay
short. `seed` makes a run reproducible. `ci_level` sets the interval
level, and `point_estimate` (mean or median) the reported estimate.

**Priors** (every method except `mle`) are a table with one block per
parameter:
- a distribution: `flat`, `normal`, `cauchy`, `laplace`, `uniform`,
  `half_normal`, `half_cauchy`, `exponential`, `gamma`, `inverse_gamma`,
  `lognormal` or `beta`;
- its arguments;
- optional lower and upper bounds.

A parameter left alone is flat. `nu` defaults to gamma(2, 0.1), and
`sigma_*` are always positive. Bounded parameters are sampled on a
transformed scale, so draws never leave the bounds.

**Outputs:**
- `params`: one row per parameter.
  - MLE: estimate, `se`, `z`, `p_value`, CI.
  - Bayes: estimate, mean, median, sd, CI, `ess`, `r_hat`, `mcse` and the
    prior used.
- `status`: item/value rows covering convergence, `n_obs`,
  log-likelihood (plus AIC/BIC for MLE), acceptance rate, divergences,
  worst R-hat and ESS, runtime and **warnings**. Warnings flag R-hat
  > 1.01, ESS < 100, divergences and a non-concave optimum.
- `residuals`: `<target>_fitted` and `<target>_residual` per equation,
  aligned to the input rows (dropped rows are blank). "Fitted" is the
  left-hand side's fitted value.
- `trace`: the draws, one row per `chain`/`draw` with an `lp` column,
  ready for the histogram and line graphers. Empty for `mle`.
- `model`: the fitted model. `predict` accepts it: for a system it
  solves all equations jointly and writes one `prediction_<variable>`
  column per equation.

**Speed.** The equations are differentiated symbolically and compiled to
numpy once, in `structural_map`. Changing a prior or the method re-runs
only the estimation. Each log-density evaluation covers all chains or
walkers in a single vectorised call. With 150 rows, MLE takes
milliseconds and NUTS (4 × 2000 iterations) about 1.5 s.

