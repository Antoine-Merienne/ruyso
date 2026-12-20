"""
Optimiser and MCMC samplers over a vectorised log-density.

Every function takes ``f(U, grad) -> (lp (C,), grad (C, k) | None)``
(``Problem.logp``) in the unconstrained space. Metropolis chains,
ensemble walkers, Laplace draws and Hessian probes are all evaluated in
one batched call; only NUTS steps one chain at a time, because each
chain's trajectory has its own length.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

import numpy as np

LogDensity = Callable[..., tuple[np.ndarray, np.ndarray | None]]


@dataclass
class OptResult:
    u: np.ndarray
    lp: float
    success: bool
    nit: int
    message: str


@dataclass
class Draws:
    u: np.ndarray  # (chains, draws, k), unconstrained
    lp: np.ndarray  # (chains, draws)
    stats: dict = field(default_factory=dict)


def optimize(
    f: LogDensity,
    u0: np.ndarray,
    *,
    method: str = "L-BFGS-B",
    max_iter: int = 1000,
    tol: float = 1e-8,
    n_starts: int = 1,
    rng: np.random.Generator,
) -> OptResult:
    """Maximise ``f`` from ``u0`` (plus ``n_starts - 1`` jittered restarts); best run wins."""
    from scipy.optimize import minimize

    def neg(u: np.ndarray):
        lp, g = f(u[None, :], True)
        if not np.isfinite(lp[0]):
            return 1e300, np.zeros_like(u)
        return -lp[0], -g[0]

    def neg_value(u: np.ndarray) -> float:
        lp = f(u[None, :], False)[0][0]
        return -lp if np.isfinite(lp) else 1e300

    best: OptResult | None = None
    for start in range(max(1, n_starts)):
        x0 = u0 if start == 0 else u0 + rng.normal(scale=1.0, size=u0.size)
        if method == "Nelder-Mead":
            res = minimize(neg_value, x0, method=method, options={"maxiter": max_iter, "xatol": tol, "fatol": tol})
        else:
            res = minimize(neg, x0, jac=True, method=method, options={"maxiter": max_iter, "gtol": tol})
        cand = OptResult(res.x, -float(res.fun), bool(res.success), int(res.nit), str(res.message))
        if best is None or cand.lp > best.lp:
            best = cand
    return best


def hessian(grad: Callable[[np.ndarray], np.ndarray], u: np.ndarray) -> np.ndarray:
    """Central differences of an analytic gradient; all 2k probes in one batched call."""
    k = u.size
    h = 1e-5 * np.maximum(1.0, np.abs(u))
    probes = np.concatenate([u + np.diag(h), u - np.diag(h)])
    g = grad(probes)
    H = (g[:k] - g[k:]) / (2 * h)[:, None]
    return 0.5 * (H + H.T)


def covariance_from_hessian(H: np.ndarray) -> tuple[np.ndarray, bool]:
    """``inv(-H)``, eigenvalues floored so it is positive definite; flag if flooring was needed."""
    w, V = np.linalg.eigh(-H)
    ok = bool(np.all(w > 0))
    w = np.maximum(w, 1e-8 * max(1.0, float(np.max(np.abs(w)))))
    return (V / w) @ V.T, ok


def laplace(f: LogDensity, mode: np.ndarray, cov: np.ndarray, draws: int, rng: np.random.Generator) -> Draws:
    """Draws from the Gaussian approximation ``N(mode, cov)`` around the MAP."""
    L = np.linalg.cholesky(cov)
    u = mode + rng.standard_normal((draws, mode.size)) @ L.T
    lp = np.concatenate([f(chunk, False)[0] for chunk in np.array_split(u, max(1, draws // 512))])
    return Draws(u[None], lp[None], {"acceptance": None})


def metropolis(
    f: LogDensity,
    u0: np.ndarray,
    cov: np.ndarray,
    *,
    draws: int,
    tune: int,
    thin: int,
    rng: np.random.Generator,
    target: float = 0.234,
) -> Draws:
    """
    Adaptive random-walk Metropolis (Haario et al.), all chains in lockstep.

    During tuning the proposal covariance is re-estimated from the pooled
    chain history and its scale follows a Robbins-Monro step towards
    ``target`` acceptance; both are frozen for the kept draws.
    """
    C, k = u0.shape
    u = u0.copy()
    lp = f(u, False)[0]
    base = 2.38**2 / k
    L = np.linalg.cholesky(cov * base)
    log_scale = 0.0
    history: list[np.ndarray] = []
    out = np.empty((C, draws, k))
    out_lp = np.empty((C, draws))
    accepted = 0
    for it in range(tune + draws * thin):
        prop = u + math.exp(log_scale) * rng.standard_normal((C, k)) @ L.T
        lpp = f(prop, False)[0]
        take = np.log(rng.random(C)) < lpp - lp
        u[take] = prop[take]
        lp[take] = lpp[take]
        if it < tune:
            log_scale += (take.mean() - target) / math.sqrt(it + 1)
            history.append(u.copy())
            if it >= 200 and it % 100 == 0:
                pooled = np.concatenate(history[len(history) // 2 :])
                emp = np.atleast_2d(np.cov(pooled, rowvar=False)) + 1e-10 * np.eye(k)
                try:
                    L = np.linalg.cholesky(emp * base)
                except np.linalg.LinAlgError:
                    pass
        elif (it - tune) % thin == 0:
            j = (it - tune) // thin
            out[:, j] = u
            out_lp[:, j] = lp
        if it >= tune:
            accepted += int(take.sum())
    return Draws(out, out_lp, {"acceptance": accepted / (C * draws * thin)})


def ensemble(
    f: LogDensity,
    u0: np.ndarray,
    *,
    draws: int,
    tune: int,
    thin: int,
    rng: np.random.Generator,
    a: float = 2.0,
) -> Draws:
    """
    Affine-invariant ensemble sampler (Goodman & Weare stretch move, the
    emcee algorithm): each half of the walkers moves against the other
    half, so one half is a single batched evaluation.
    """
    W, k = u0.shape
    half = W // 2
    u = u0.copy()
    lp = f(u, False)[0]
    out = np.empty((W, draws, k))
    out_lp = np.empty((W, draws))
    accepted = 0
    for it in range(tune + draws * thin):
        for mine, theirs in ((slice(0, half), slice(half, W)), (slice(half, W), slice(0, half))):
            S, O = u[mine], u[theirs]
            ns = S.shape[0]
            z = ((a - 1.0) * rng.random(ns) + 1.0) ** 2 / a
            c = O[rng.integers(0, O.shape[0], ns)]
            prop = c + z[:, None] * (S - c)
            lpp = f(prop, False)[0]
            take = np.log(rng.random(ns)) < (k - 1) * np.log(z) + lpp - lp[mine]
            S[take] = prop[take]
            lp[mine][take] = lpp[take]
            if it >= tune:
                accepted += int(take.sum())
        if it >= tune and (it - tune) % thin == 0:
            j = (it - tune) // thin
            out[:, j] = u
            out_lp[:, j] = lp
    return Draws(out, out_lp, {"acceptance": accepted / (W * draws * thin)})


def nuts(
    f: LogDensity,
    u0: np.ndarray,
    minv: np.ndarray,
    *,
    draws: int,
    tune: int,
    rng: np.random.Generator,
    target: float = 0.8,
    max_treedepth: int = 10,
) -> Draws:
    """
    No-U-Turn sampler (Hoffman & Gelman 2014, efficient slice version)
    with dual-averaging step size and a **dense** metric: ``minv`` is the
    Laplace covariance (one windowed re-estimate during tuning). Every
    chain starts at the MAP, so the posterior is close to isotropic from
    the first step; a diagonal metric left an intercept/slope pair at
    11 leapfrogs per draw.
    """
    # ponytail: chains run one after another; joblib chains when not frozen would cut wall time.
    C, k = u0.shape
    out = np.empty((C, draws, k))
    out_lp = np.empty((C, draws))
    divergences = 0
    accept: list[float] = []
    depth_hits = 0
    for c in range(C):
        u, lp_, d, acc, hits = _nuts_chain(f, u0[c].copy(), minv.copy(), draws, tune, target, max_treedepth, rng)
        out[c], out_lp[c] = u, lp_
        divergences += d
        accept.append(acc)
        depth_hits += hits
    return Draws(
        out,
        out_lp,
        {"acceptance": float(np.mean(accept)), "divergences": divergences, "max_treedepth_hits": depth_hits},
    )


def _nuts_chain(f, u, minv, draws, tune, target, max_depth, rng):
    k = u.size

    def f1(x):
        lp, g = f(x[None, :], True)
        return lp[0], g[0]

    metric = {"minv": minv, "chol": np.linalg.cholesky(np.linalg.inv(minv))}

    def momentum():
        return metric["chol"] @ rng.standard_normal(k)  # r ~ N(0, M), M = inv(minv)

    def joint(lp, r):
        return lp - 0.5 * r @ metric["minv"] @ r

    def turning(dx, rm, rp):
        mv = metric["minv"]
        return dx @ (mv @ rm) >= 0 and dx @ (mv @ rp) >= 0

    def leapfrog(x, r, g, eps):
        r = r + 0.5 * eps * g
        x = x + eps * (metric["minv"] @ r)
        lp, g = f1(x)
        return x, r + 0.5 * eps * g, g, lp

    divergent = [0]

    def build(x, r, g, logu, v, j, eps, joint0):
        if j == 0:
            x1, r1, g1, lp1 = leapfrog(x, r, g, v * eps)
            h = joint(lp1, r1)
            if not np.isfinite(h):
                h = -np.inf
            n1 = int(logu <= h)
            s1 = logu < h + 1000.0
            if not s1:
                divergent[0] += 1
            a = min(1.0, math.exp(h - joint0)) if np.isfinite(h) else 0.0
            return x1, r1, g1, x1, r1, g1, x1, lp1, g1, n1, s1, a, 1
        xm, rm, gm, xp, rp, gp, x1, lp1, g1, n1, s1, a1, na1 = build(x, r, g, logu, v, j - 1, eps, joint0)
        if s1:
            if v == -1:
                xm, rm, gm, _, _, _, x2, lp2, g2, n2, s2, a2, na2 = build(xm, rm, gm, logu, v, j - 1, eps, joint0)
            else:
                _, _, _, xp, rp, gp, x2, lp2, g2, n2, s2, a2, na2 = build(xp, rp, gp, logu, v, j - 1, eps, joint0)
            if n1 + n2 > 0 and rng.random() < n2 / (n1 + n2):
                x1, lp1, g1 = x2, lp2, g2
            a1 += a2
            na1 += na2
            s1 = s2 and turning(xp - xm, rm, rp)
            n1 += n2
        return xm, rm, gm, xp, rp, gp, x1, lp1, g1, n1, s1, a1, na1

    def find_eps(x, lp, g):
        eps = 1.0
        r = momentum()
        h0 = joint(lp, r)
        _, r1, _, lp1 = leapfrog(x, r, g, eps)
        h1 = joint(lp1, r1)
        up = 1 if np.isfinite(h1) and h1 - h0 > math.log(0.5) else -1
        for _ in range(100):
            _, r1, _, lp1 = leapfrog(x, r, g, eps)
            h1 = joint(lp1, r1)
            ratio = h1 - h0 if np.isfinite(h1) else -np.inf
            if up == 1 and not ratio > math.log(0.5):
                break
            if up == -1 and ratio > math.log(0.5):
                break
            eps *= 2.0**up
        return eps

    lp, g = f1(u)
    eps = find_eps(u, lp, g)
    mu, hbar, log_eps_bar, t = math.log(10 * eps), 0.0, 0.0, 0
    w_start, w_end = int(0.15 * tune), int(0.9 * tune)
    window: list[np.ndarray] = []
    out = np.empty((draws, k))
    out_lp = np.empty(draws)
    accept_sum = 0.0
    depth_hits = 0
    for it in range(tune + draws):
        if it == tune:
            divergent[0] = 0
        r0 = momentum()
        joint0 = joint(lp, r0)
        logu = joint0 + math.log(max(rng.random(), 1e-300))
        xm = xp = u
        rm = rp = r0
        gm = gp = g
        j, nvalid, s = 0, 1, True
        a_sum, n_a = 0.0, 0
        while s and j < max_depth:
            v = 1 if rng.random() < 0.5 else -1
            if v == -1:
                xm, rm, gm, _, _, _, x1, lp1, g1, n1, s1, a1, na1 = build(xm, rm, gm, logu, v, j, eps, joint0)
            else:
                _, _, _, xp, rp, gp, x1, lp1, g1, n1, s1, a1, na1 = build(xp, rp, gp, logu, v, j, eps, joint0)
            if s1 and rng.random() < n1 / nvalid:
                u, lp, g = x1, lp1, g1
            nvalid += n1
            a_sum += a1
            n_a += na1
            s = s1 and turning(xp - xm, rm, rp)
            j += 1
        stat = a_sum / max(n_a, 1)
        if it < tune:
            t += 1
            hbar = (1 - 1 / (t + 10)) * hbar + (target - stat) / (t + 10)
            log_eps = mu - math.sqrt(t) / 0.05 * hbar
            eta = t**-0.75
            log_eps_bar = eta * log_eps + (1 - eta) * log_eps_bar
            eps = math.exp(log_eps)
            if w_start <= it < w_end:
                window.append(u.copy())
            if it == w_end - 1 and len(window) > 10:
                nw = len(window)
                emp = np.atleast_2d(np.cov(np.array(window), rowvar=False))
                reg = (nw / (nw + 5.0)) * emp + 1e-3 * (5.0 / (nw + 5.0)) * np.eye(k)
                try:
                    metric.update(minv=reg, chol=np.linalg.cholesky(np.linalg.inv(reg)))
                except np.linalg.LinAlgError:
                    pass
                eps = find_eps(u, lp, g)
                mu, hbar, log_eps_bar, t = math.log(10 * eps), 0.0, 0.0, 0
            if it == tune - 1:
                eps = math.exp(log_eps_bar) if t else eps
        else:
            out[it - tune] = u
            out_lp[it - tune] = lp
            accept_sum += stat
            depth_hits += int(j >= max_depth)
    return out, out_lp, divergent[0], accept_sum / max(draws, 1), depth_hits
