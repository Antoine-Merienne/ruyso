"""
MCMC diagnostics: split R-hat, effective sample size (Geyer initial
monotone sequence on FFT autocorrelations, as Stan), MCSE, and the
posterior summary table.
"""

from __future__ import annotations

import numpy as np


def _split(x: np.ndarray) -> np.ndarray:
    """(chains, draws) -> (2*chains, draws//2): each chain cut in two halves."""
    half = x.shape[1] // 2
    return np.concatenate([x[:, :half], x[:, x.shape[1] - half :]])


def rhat(x: np.ndarray) -> float:
    s = _split(x)
    m, n = s.shape
    if n < 2:
        return float("nan")
    W = s.var(axis=1, ddof=1).mean()
    B = n * s.mean(axis=1).var(ddof=1)
    if W <= 0:
        return float("nan")
    return float(np.sqrt(((n - 1) / n * W + B / n) / W))


def ess(x: np.ndarray) -> float:
    s = _split(x)
    m, n = s.shape
    if n < 4:
        return float("nan")
    centred = s - s.mean(axis=1, keepdims=True)
    size = 2 ** int(np.ceil(np.log2(2 * n)))
    spec = np.fft.rfft(centred, size, axis=1)
    acov = np.fft.irfft(spec * np.conj(spec), size, axis=1)[:, :n] / n
    W = (acov[:, 0] * n / (n - 1)).mean()
    var_plus = (n - 1) / n * W + (s.mean(axis=1).var(ddof=1) if m > 1 else 0.0)
    if var_plus <= 0:
        return float("nan")
    rho = 1.0 - (W - acov.mean(axis=0)) / var_plus
    rho[0] = 1.0
    pairs = []
    for t in range(0, n - 1, 2):
        p = rho[t] + rho[t + 1]
        if p < 0:
            break
        pairs.append(p)
    tau = -1.0 + 2.0 * np.sum(np.minimum.accumulate(pairs)) if pairs else 1.0
    return float(m * n / max(tau, 1.0 / np.log10(m * n)))


def summary(names: list[str], X: np.ndarray, ci_level: float, point: str):
    """One row per parameter from draws ``X (chains, draws, k)``."""
    import pandas as pd

    lo_q, hi_q = (1 - ci_level) / 2, 1 - (1 - ci_level) / 2
    rows = []
    for j, name in enumerate(names):
        x = X[..., j]
        flat = x.ravel()
        sd = float(flat.std(ddof=1)) if flat.size > 1 else float("nan")
        e = ess(x) if x.shape[0] > 1 or x.shape[1] > 4 else float("nan")
        rows.append(
            {
                "parameter": name,
                "estimate": float(np.mean(flat) if point == "mean" else np.median(flat)),
                "mean": float(np.mean(flat)),
                "median": float(np.median(flat)),
                "sd": sd,
                "ci_low": float(np.quantile(flat, lo_q)),
                "ci_high": float(np.quantile(flat, hi_q)),
                "ess": e,
                "r_hat": rhat(x) if x.shape[0] > 1 else float("nan"),
                "mcse": sd / np.sqrt(e) if e and np.isfinite(e) else float("nan"),
            }
        )
    return pd.DataFrame(rows)
