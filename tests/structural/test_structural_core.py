"""
Tests for ``ruyso_app.structural``: parsing, the generated likelihood
and its gradient, the estimators and the diagnostics.
"""

import pickle

import numpy as np
import pandas as pd
import pytest

from ruyso_app.structural import PARAMETER, diagnostics
from ruyso_app.structural.estimate import Options, estimate
from ruyso_app.structural.model import Problem, StructuralError, compile_mapped, parse

_SIMULTANEOUS = "q = a1 + b1*p + c1*x + e1\np = a2 + b2*q + c2*z + e2"


def _regression(n=200, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=n)
    return pd.DataFrame({"x": x, "y": 1.5 + 2.0 * x + 0.5 * rng.normal(size=n)})


def _market(n=2000, seed=1):
    """Demand q = 10 - p + x + e1, supply q = 2 + p + z + e2, corr(e1, e2) = 0.5."""
    rng = np.random.default_rng(seed)
    x, z = rng.normal(size=(2, n))
    e1, e2 = rng.multivariate_normal([0, 0], [[1, 0.5], [0.5, 1]], size=n).T
    p = (2 - 10 + z - x + e2 - e1) / (-1 - 1)
    q = 10 - p + x + e1
    return pd.DataFrame({"q": q, "p": p, "x": x, "z": z})


def _mapped(text, df, errors="normal", mapping=None):
    return compile_mapped(parse(text, errors), mapping or {}, list(df.columns))


# --------------------------------------------------------------------------
# parse / map
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, message",
    [
        ("y = lambda*x + e", "use lam"),
        ("y = a*exp(e)", "must be added"),
        ("y = foo(x) + e", "unknown function"),
        ("y = a = b", "exactly one '='"),
        ("y + e = a*x", "right-hand side"),
        ("y = a + e1 + e2", "one error term"),
        ("y = a + e\nz = b + e", "already used"),
        ("y = a + lag(x, 0) + e", "lag takes"),
        ("y = a + x.mean + e", "not allowed"),
        ("", "no equations"),
    ],
)
def test_parse_rejects_with_a_readable_message(text, message):
    with pytest.raises(StructuralError, match=message):
        parse(text)


def test_parse_keeps_greek_names_as_symbols_and_reads_caret_as_power():
    spec = parse("y = beta*x^2 + gamma + e  # a comment")
    assert spec.ruyso_symbols == ["y", "beta", "x", "gamma"]
    assert spec.equations[0].error == "e"


def test_mapping_roles_and_endogenous_count():
    df = _regression()
    mapped = _mapped("y = a + b*x + e", df)
    assert mapped.params == ["a", "b"] and mapped.noise == ["sigma_e"]
    # Mapping y to a parameter leaves no dependent variable.
    with pytest.raises(StructuralError, match="dependent variable"):
        _mapped("y = a + b*x + e", df, mapping={"y": PARAMETER})
    # Explicit mapping to a renamed column.
    mapped = _mapped("out = a + b*inp", df, mapping={"out": "y", "inp": "x"})
    assert mapped.columns == {"out": "y", "inp": "x"} and mapped.noise == ["sigma_out"]
    with pytest.raises(StructuralError, match="not in the input table"):
        _mapped("y = a + b*x", df, mapping={"x": "nope"})
    with pytest.raises(StructuralError, match="lag"):
        _mapped("y = a + lag(b, 1)", df)


# --------------------------------------------------------------------------
# likelihood
# --------------------------------------------------------------------------

_GRADIENT_CASES = [
    ("y = alpha + beta*x + e", "normal"),
    ("y = alpha + beta*x + e", "student_t"),
    (_SIMULTANEOUS, "normal"),
    (_SIMULTANEOUS, "normal_correlated"),
    ("(w**lam - 1)/lam = a + b*x + e", "normal"),  # Jacobian depends on data and theta
    ("log(w) = k + b*exp(c*x) + d*lag(w, 1)", "student_t"),
]


@pytest.mark.parametrize("text, errors", _GRADIENT_CASES)
@pytest.mark.parametrize("bayes", [False, True])
def test_gradient_matches_finite_differences(text, errors, bayes):
    rng = np.random.default_rng(0)
    df = _market(300)
    df["y"], df["w"] = df["q"], np.exp(0.3 * df["x"] + 0.1 * rng.normal(size=len(df)))
    mapped = _mapped(text, df, errors)
    priors = {"alpha": {"dist": "normal", "a": 0, "b": 3}, "beta": {"dist": "uniform", "a": -5, "b": 5}}
    prob = Problem(mapped, df, priors if bayes else None)
    U = prob.to_u(prob.initial_x()[None]) + rng.normal(scale=0.05, size=(3, prob.k))
    lp, g = prob.logp(U)
    assert np.all(np.isfinite(lp))
    np.testing.assert_allclose(prob.logp(U, grad=False)[0], lp)
    h = 1e-6
    numeric = np.empty_like(g)
    for j in range(prob.k):
        step = np.zeros(prob.k)
        step[j] = h
        numeric[:, j] = (prob.logp(U + step, False)[0] - prob.logp(U - step, False)[0]) / (2 * h)
    np.testing.assert_allclose(g, numeric, rtol=1e-4, atol=1e-4 * (1 + np.abs(g).max()))


def test_jacobian_classes():
    df = _market(50)
    df["w"] = np.exp(df["x"])
    assert _mapped("q = a + b*x + e", df).j_class == "const"
    assert _mapped(_SIMULTANEOUS, df).j_class == "theta"
    assert _mapped("(w**lam - 1)/lam = a + e", df).j_class == "full"


def test_undefined_left_hand_side_is_reported():
    df = _regression()
    with pytest.raises(StructuralError, match="undefined"):
        Problem(_mapped("log(y) = a + b*x", df), df)


def test_mapped_structure_pickles_without_its_compiled_functions():
    mapped = _mapped("y = a + b*x + e", _regression())
    mapped.functions()
    clone = pickle.loads(pickle.dumps(mapped))
    assert clone._fns is None and "fast_main" in clone.functions()


# --------------------------------------------------------------------------
# estimation
# --------------------------------------------------------------------------


def test_mle_matches_ordinary_least_squares():
    import statsmodels.api as sm

    df = _regression()
    out = estimate(_mapped("y = a + b*x + e", df), df, "mle", None, Options())
    ols = sm.OLS(df["y"], sm.add_constant(df["x"])).fit()
    est = out["params"].set_index("parameter")["estimate"]
    np.testing.assert_allclose(est[["a", "b"]], ols.params, rtol=1e-5)
    np.testing.assert_allclose(est["sigma_e"], np.sqrt(ols.ssr / len(df)), rtol=1e-4)
    se = out["params"].set_index("parameter")["se"]
    np.testing.assert_allclose(se[["a", "b"]], ols.bse * np.sqrt((len(df) - 2) / len(df)), rtol=1e-3)
    status = dict(zip(out["status"]["item"], out["status"]["value"]))
    assert status["warnings"] == "none" and out["trace"] is None


def test_fiml_recovers_a_simultaneous_system_that_ols_gets_wrong():
    import statsmodels.api as sm

    df = _market()
    ols = sm.OLS(df["q"], sm.add_constant(df[["p", "x"]])).fit()
    assert abs(ols.params["p"] - -1) > 0.3  # simultaneity bias

    out = estimate(_mapped(_SIMULTANEOUS, df, "normal_correlated"), df, "mle", None, Options())
    est = out["params"].set_index("parameter")["estimate"]
    truth = {"a1": 10, "b1": -1, "c1": 1, "a2": -2, "b2": 1, "c2": -1, "corr_e1_e2": -0.5}
    for name, value in truth.items():
        assert est[name] == pytest.approx(value, abs=0.15), name


@pytest.mark.parametrize("method", ["map_laplace", "metropolis", "ensemble", "nuts"])
def test_bayesian_methods_agree_with_mle_under_flat_priors(method):
    df = _regression()
    mapped = _mapped("y = a + b*x + e", df)
    mle = estimate(mapped, df, "mle", None, Options())["params"].set_index("parameter")
    out = estimate(mapped, df, method, {}, Options(draws=600, tune=400, walkers=16))
    post = out["params"].set_index("parameter")
    for name in ("a", "b"):
        assert abs(post.loc[name, "mean"] - mle.loc[name, "estimate"]) < 0.5 * post.loc[name, "sd"]
        assert post.loc[name, "sd"] == pytest.approx(mle.loc[name, "se"], rel=0.25)
    if method == "nuts":
        assert post["r_hat"].max() < 1.01
    assert len(out["trace"]) == (1 if method == "map_laplace" else (16 if method == "ensemble" else 4)) * 600


def test_priors_shift_the_posterior_and_bounds_hold():
    df = _regression()
    mapped = _mapped("y = a + b*x + e", df)
    priors = {"b": {"dist": "normal", "a": 5.0, "b": 0.001}, "a": {"dist": "flat", "upper": 1.0}}
    out = estimate(mapped, df, "nuts", priors, Options(draws=300, tune=300))
    post = out["params"].set_index("parameter")
    assert post.loc["b", "mean"] == pytest.approx(5.0, abs=0.01)
    assert out["trace"]["a"].max() <= 1.0
    assert post.loc["b", "prior"] == "normal(5, 0.001)"


def test_fixed_seed_reproduces_the_draws():
    df = _regression()
    mapped = _mapped("y = a + b*x + e", df)
    runs = [estimate(mapped, df, "metropolis", {}, Options(draws=100, tune=100, seed=7))["trace"] for _ in range(2)]
    pd.testing.assert_frame_equal(*runs)


def test_residuals_and_predict_for_a_system():
    df = _market(500)
    out = estimate(_mapped(_SIMULTANEOUS, df, "normal_correlated"), df, "mle", None, Options())
    res = out["residuals"]
    assert list(res.columns) == ["q_fitted", "q_residual", "p_fitted", "p_residual"]
    np.testing.assert_allclose(res["q_fitted"] + res["q_residual"], df["q"])
    model = out["model"]
    assert list(model.feature_names_in_) == ["x", "z"] and model.ruyso_names == ["q", "p"]
    pred = model.predict(df[["x", "z"]])
    # The prediction solves both equations with the errors at zero.
    est = model.estimates
    np.testing.assert_allclose(pred[:, 0], est["a1"] + est["b1"] * pred[:, 1] + est["c1"] * df["x"], atol=1e-8)
    np.testing.assert_allclose(pred[:, 1], est["a2"] + est["b2"] * pred[:, 0] + est["c2"] * df["z"], atol=1e-8)


def test_lag_drops_the_first_rows():
    df = _regression()
    out = estimate(_mapped("y = a + b*lag(x, 2) + e", df), df, "mle", None, Options())
    status = dict(zip(out["status"]["item"], out["status"]["value"]))
    assert status["n_obs"] == str(len(df) - 2)
    assert out["residuals"]["y_residual"].iloc[:2].isna().all()


# --------------------------------------------------------------------------
# diagnostics
# --------------------------------------------------------------------------


def test_rhat_and_ess_on_independent_draws():
    draws = np.random.default_rng(0).normal(size=(4, 1000))
    assert diagnostics.rhat(draws) == pytest.approx(1.0, abs=0.01)
    assert diagnostics.ess(draws) == pytest.approx(4000, rel=0.15)
    stuck = draws + np.arange(4)[:, None]  # chains centred apart
    assert diagnostics.rhat(stuck) > 1.5
