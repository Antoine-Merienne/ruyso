"""
The ``structural_estimate`` driver: bind data, optimise, sample, summarise.

Every method starts with an optimisation (the MLE, or the MAP when there
are priors); the samplers then start from that mode with the Laplace
covariance as their proposal / metric, which is what keeps tuning short.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import numpy as np

from ruyso_app.structural import diagnostics, samplers
from ruyso_app.structural.model import FittedStructure, MappedStructure, Problem, StructuralError

METHODS = ("mle", "map_laplace", "metropolis", "ensemble", "nuts")


@dataclass
class Options:
    seed: int = 0
    ci_level: float = 0.95
    point_estimate: str = "mean"
    optimizer: str = "L-BFGS-B"
    max_iter: int = 1000
    tol: float = 1e-8
    n_starts: int = 1
    chains: int = 4
    draws: int = 1000
    tune: int = 1000
    thin: int = 1
    target_accept: float = 0.8
    max_treedepth: int = 10
    walkers: int = 32
    stretch_a: float = 2.0


def estimate(
    mapped: MappedStructure, df: Any, method: str, priors: dict | None, opts: Options
) -> dict[str, Any]:
    """Returns the node outputs: ``params``, ``status``, ``residuals``, ``trace``, ``model``."""
    import pandas as pd

    if method not in METHODS:
        raise StructuralError(f"unknown method {method!r}")
    started = time.perf_counter()
    bayes = method != "mle"
    prob = Problem(mapped, df, (priors or {}) if bayes else None)
    rng = np.random.default_rng(opts.seed)
    names, k = prob.names, prob.k
    warnings: list[str] = []

    u0 = prob.to_u(prob.initial_x()[None])[0]
    opt = samplers.optimize(
        prob.logp, u0, method=opts.optimizer, max_iter=opts.max_iter, tol=opts.tol,
        n_starts=opts.n_starts, rng=rng,
    )
    if not np.isfinite(opt.lp) or opt.lp <= -1e299:
        raise StructuralError(
            "the likelihood is not finite anywhere the optimiser looked: check the equations, "
            "the mapping, and that the bounds allow a valid starting point."
        )
    if not opt.success:
        warnings.append(f"optimiser: {opt.message}")
    status: dict[str, Any] = {
        "method": method,
        "error_distribution": mapped.errors,
        "n_obs": prob.n,
        "n_params": k,
        "optimizer_converged": opt.success,
        "optimizer_iterations": opt.nit,
    }
    trace = None

    if method == "mle":
        from scipy.stats import norm

        point = prob.to_x(opt.u[None])[0][0]
        H = samplers.hessian(lambda X: prob.loglik(X)[1], point)
        cov, ok = samplers.covariance_from_hessian(H)
        if not ok:
            warnings.append(
                "the Hessian is not negative definite at the optimum: standard errors are "
                "unreliable (is every parameter identified?)"
            )
        se = np.sqrt(np.diag(cov))
        z = point / se
        crit = norm.ppf(0.5 + opts.ci_level / 2)
        params = pd.DataFrame(
            {
                "parameter": names,
                "estimate": point,
                "se": se,
                "z": z,
                "p_value": 2 * norm.sf(np.abs(z)),
                "ci_low": point - crit * se,
                "ci_high": point + crit * se,
            }
        )
        ll = float(prob.loglik(point[None], grad=False)[0][0])
        status.update(log_likelihood=ll, aic=2 * k - 2 * ll, bic=k * np.log(prob.n) - 2 * ll)
        if mapped.errors == "normal_correlated":
            S = prob.residual_cov(point[None])[0] / prob.n
            params = pd.concat([params, _sigma_rows(mapped, S[None, None])], ignore_index=True)
    else:
        mode = opt.u
        cov, ok = samplers.covariance_from_hessian(samplers.hessian(lambda U: prob.logp(U)[1], mode))
        if not ok:
            warnings.append("the posterior mode is not a clear maximum (flat or improper posterior?)")
        L = np.linalg.cholesky(cov)
        if method == "map_laplace":
            draws = samplers.laplace(prob.logp, mode, cov, opts.draws, rng)
        else:
            C = opts.chains
            if method == "ensemble":
                C = max(opts.walkers, 2 * k + 2)
                C += C % 2
                if C != opts.walkers:
                    warnings.append(f"ensemble: using {C} walkers (needs an even number >= 2 x parameters)")
            starts = mode + 0.1 * rng.standard_normal((C, k)) @ L.T
            if method == "metropolis":
                draws = samplers.metropolis(
                    prob.logp, starts, cov, draws=opts.draws, tune=opts.tune, thin=opts.thin, rng=rng
                )
            elif method == "ensemble":
                draws = samplers.ensemble(
                    prob.logp, starts, draws=opts.draws, tune=opts.tune, thin=opts.thin, rng=rng, a=opts.stretch_a
                )
            else:
                draws = samplers.nuts(
                    prob.logp, starts, cov, draws=opts.draws, tune=opts.tune, rng=rng,
                    target=opts.target_accept, max_treedepth=opts.max_treedepth,
                )
        shape = draws.u.shape
        X = prob.to_x(draws.u.reshape(-1, k))[0].reshape(shape)
        params = diagnostics.summary(names, X, opts.ci_level, opts.point_estimate)
        if method == "map_laplace":
            params["estimate"] = prob.to_x(mode[None])[0][0]
        params.insert(len(params.columns), "prior", [p.describe() for p in prob.priors])
        point = params["estimate"].to_numpy()
        if mapped.errors == "normal_correlated":
            params = pd.concat(
                [params, _sigma_rows(mapped, _sigma_draws(prob, X, rng), opts.ci_level, opts.point_estimate)],
                ignore_index=True,
            )
        status["log_likelihood_at_estimate"] = float(prob.loglik(point[None], grad=False)[0][0])
        for key, value in draws.stats.items():
            if value is not None:
                status[key] = value
        if method != "map_laplace":
            max_rhat, min_ess = float(params["r_hat"].max()), float(params["ess"].min())
            status.update(max_r_hat=max_rhat, min_ess=min_ess)
            if max_rhat > 1.01:
                warnings.append(f"R-hat up to {max_rhat:.3f} (> 1.01): chains disagree; run longer")
            if min_ess < 100:
                warnings.append(f"effective sample size down to {min_ess:.0f}: run longer")
        if draws.stats.get("divergences"):
            warnings.append(f"{draws.stats['divergences']} divergent transition(s): raise target_accept")
        trace = pd.DataFrame(X.reshape(-1, k), columns=names)
        trace.insert(0, "draw", np.tile(np.arange(shape[1]), shape[0]))
        trace.insert(0, "chain", np.repeat(np.arange(shape[0]), shape[1]))
        trace["lp"] = draws.lp.ravel()

    R, lhs = prob.evaluate(point)
    residuals = pd.DataFrame(index=prob.index)
    for i, target in enumerate(mapped.targets):
        residuals[f"{target}_fitted"] = lhs[:, i] - R[:, i]
        residuals[f"{target}_residual"] = R[:, i]
    residuals = residuals.reindex(df.index)

    status["runtime_s"] = round(time.perf_counter() - started, 3)
    status["warnings"] = "; ".join(warnings) or "none"
    model = FittedStructure(
        mapped=mapped,
        estimates=dict(zip(names, map(float, point))),
        method=method,
        y_start=[float(np.mean(prob.D[mapped.data.index(y)])) for y in mapped.endogenous],
    )
    return {
        "params": params,
        "status": pd.DataFrame({"item": list(status), "value": [str(v) for v in status.values()]}),
        "residuals": residuals,
        "trace": trace,
        "model": model,
    }


def _sigma_draws(prob: Problem, X: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Sigma | theta, data ~ inverse-Wishart(R'R, n) under the Jeffreys prior it was integrated with."""
    from scipy.stats import invwishart

    C, N, k = X.shape
    S = prob.residual_cov(X.reshape(-1, k))
    m = prob.m
    out = np.empty((C * N, m, m))
    for i, s in enumerate(S):
        try:
            out[i] = np.atleast_2d(invwishart.rvs(df=prob.n, scale=s, random_state=rng))
        except (ValueError, np.linalg.LinAlgError):
            out[i] = np.nan
    return out.reshape(C, N, m, m)


def _sigma_rows(mapped: MappedStructure, Sig: np.ndarray, ci_level: float = 0.95, point: str = "mean"):
    """Error scales and correlations as extra parameter rows, from Sigma draws ``(C, N, m, m)``."""
    m = mapped.m
    sd = np.sqrt(np.diagonal(Sig, axis1=-2, axis2=-1))
    cols = [sd[..., i] for i in range(m)]
    names = [f"sigma_{label}" for label in mapped.labels]
    for a in range(m):
        for b in range(a + 1, m):
            cols.append(Sig[..., a, b] / (sd[..., a] * sd[..., b]))
            names.append(f"corr_{mapped.labels[a]}_{mapped.labels[b]}")
    rows = diagnostics.summary(names, np.stack(cols, -1), ci_level, point)
    if Sig.shape[:2] == (1, 1):  # MLE: a point, no spread
        rows = rows[["parameter", "estimate"]]
    return rows
