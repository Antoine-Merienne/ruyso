"""
Structural models: equations the user writes, estimated by maximum
likelihood or Bayesian sampling.

* ``structural_model``    -- the equations (edited in the Structural Model tab)
* ``structural_map``      -- which symbol is which column; the rest are parameters
* ``structural_estimate`` -- MLE, MAP + Laplace, Metropolis, ensemble or NUTS

The numerical work lives in ``ruyso_app.structural`` and is imported
inside ``run()``: the symbolic part (parse, differentiate, generate numpy
code) happens once in ``structural_map``, so editing a prior or the
method re-runs only the estimation.
"""

from __future__ import annotations

import json
from typing import Any, Literal

from ruyso_app.core.node import Node, NodeParams
from ruyso_app.core.params import (
    code_field,
    column_map_field,
    prior_table_field,
    unit_interval_field,
    visible_field,
)
from ruyso_app.core.port import Port
from ruyso_app.core.registry import register_node
from ruyso_app.structural import PARAMETER

_SAMPLERS = ("metropolis", "ensemble", "nuts")


def _json_dict(node_type: str, field: str, text: str) -> dict:
    try:
        value = json.loads(text or "{}")
    except ValueError:
        raise ValueError(f"{node_type}: could not read {field} as JSON.") from None
    if not isinstance(value, dict):
        raise ValueError(f"{node_type}: {field} must be a JSON object.")
    return value


class StructuralModelParams(NodeParams):
    """
    Attributes:
        equations: One equation per line, ``lhs = rhs + e``. Names matching
            e, e1, e_x, eps…, u… are error terms (one per equation,
            optional, added); ``^`` is a power; functions are exp, log,
            sqrt, abs, sin, cos, tanh and lag(x, k).
        errors: Distribution of the error terms. ``normal``: independent,
            one ``sigma_<eq>`` each. ``normal_correlated``: one full
            covariance matrix, integrated out (no sigma parameters).
            ``student_t``: independent, heavy-tailed, ``sigma_<eq>`` + ``nu``.
    """

    equations: str = code_field(default="y = alpha + beta*x + e")
    errors: Literal["normal", "normal_correlated", "student_t"] = "normal"


@register_node
class StructuralModel(Node):
    """A model written as equations."""

    node_type = "structural_model"
    category = "model"
    tagline = (
        "A model written as equations, one per line, e.g. y = alpha + beta*x + e. "
        "Edit them in the Structural Model tab, then map the symbols to columns."
    )
    inputs = []
    outputs = [Port(name="model", dtype="model")]
    params_schema = StructuralModelParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        from ruyso_app.structural.model import parse

        return {"model": parse(self.params.equations, self.params.errors)}


class StructuralMapParams(NodeParams):
    """
    Attributes:
        mapping: JSON ``{symbol: column | "‹parameter›"}``. A symbol left
            unset is the column of the same name if there is one,
            otherwise a parameter.
    """

    mapping: str = column_map_field(keys_from="ruyso_symbols", extra_choices=[PARAMETER])


@register_node
class StructuralMap(Node):
    """Map a structural model's symbols to columns; the rest are parameters."""

    node_type = "structural_map"
    category = "model"
    tagline = (
        "Says which symbol of the equations is which column; every other symbol is a "
        "parameter to estimate. Unset symbols named like a column use that column."
    )
    inputs = [Port(name="df", dtype="dataframe"), Port(name="model", dtype="model")]
    outputs = [Port(name="model", dtype="model")]
    params_schema = StructuralMapParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        from ruyso_app.structural.model import StructuralSpec, compile_mapped

        spec = inputs["model"]
        if not isinstance(spec, StructuralSpec):
            raise ValueError(f"{self.node_type}: wire a structural_model node into 'model'.")
        mapping = _json_dict(self.node_type, "mapping", self.params.mapping)
        columns = [str(c) for c in inputs["df"].columns]
        return {"model": compile_mapped(spec, mapping, columns)}


class StructuralEstimateParams(NodeParams):
    """
    Attributes:
        method: ``mle`` maximum likelihood (no priors); ``map_laplace`` the
            posterior mode plus a Gaussian approximation (instant);
            ``metropolis`` adaptive random-walk Metropolis; ``ensemble``
            affine-invariant ensemble sampler (emcee's algorithm, no
            gradients); ``nuts`` the No-U-Turn sampler (gradient-based,
            the most efficient per draw).
        priors: JSON ``{param: {"dist", "a", "b", "lower", "upper"}}``
            (edited as a table). Unset = flat; ``nu`` defaults to gamma(2, 0.1).
        optimizer / n_starts / max_iter: the optimisation every method
            starts with (the MLE or the MAP); samplers start there.
        chains / walkers / draws / tune / thin: sampler size. ``tune``
            draws adapt the sampler and are discarded.
        target_accept / max_treedepth: NUTS step-size target and
            trajectory cap; raise target_accept on divergences.
        stretch_a: the ensemble's stretch-move scale.
        point_estimate: posterior mean or median as the reported estimate.
        ci_level: interval level (Wald for MLE, equal-tailed for samples).
        seed: random seed; results are reproducible for a fixed seed.
    """

    method: Literal["mle", "map_laplace", "metropolis", "ensemble", "nuts"] = "mle"
    priors: str = prior_table_field(visible_unless=("method", "mle"))
    optimizer: Literal["L-BFGS-B", "Nelder-Mead"] = "L-BFGS-B"
    n_starts: int = visible_field(1, visible_when_in=("method", ("mle", "map_laplace")), ge=1, le=100)
    max_iter: int = visible_field(1000, visible_when_in=("method", ("mle", "map_laplace")), ge=1)
    chains: int = visible_field(4, visible_when_in=("method", ("metropolis", "nuts")), ge=1, le=64)
    walkers: int = visible_field(32, visible_when=("method", "ensemble"), ge=4, le=1024)
    draws: int = visible_field(1000, visible_unless=("method", "mle"), ge=10)
    tune: int = visible_field(1000, visible_when_in=("method", _SAMPLERS), ge=0)
    thin: int = visible_field(1, visible_when_in=("method", ("metropolis", "ensemble")), ge=1)
    target_accept: float = unit_interval_field(
        0.8, lo=0.5, hi=0.99, visible_when=("method", "nuts")
    )
    max_treedepth: int = visible_field(10, visible_when=("method", "nuts"), ge=1, le=15)
    stretch_a: float = visible_field(2.0, visible_when=("method", "ensemble"), gt=1.0)
    point_estimate: Literal["mean", "median"] = visible_field("mean", visible_when_in=("method", _SAMPLERS))
    ci_level: float = unit_interval_field(0.95, lo=0.5, hi=0.999, step=0.005)
    seed: int = 0


@register_node
class StructuralEstimate(Node):
    """Estimate a mapped structural model by maximum likelihood or Bayesian sampling."""

    node_type = "structural_estimate"
    category = "model"
    tagline = (
        "Estimates the parameters of a mapped structural model: maximum likelihood, or "
        "Bayesian with a prior per parameter. Outputs the parameter table, a status "
        "table, residuals, the posterior draws and the fitted model."
    )
    inputs = [Port(name="df", dtype="dataframe"), Port(name="model", dtype="model")]
    outputs = [
        Port(name="params", dtype="dataframe"),
        Port(name="status", dtype="dataframe"),
        Port(name="residuals", dtype="dataframe"),
        Port(name="trace", dtype="dataframe", required=False),
        Port(name="model", dtype="model"),
    ]
    params_schema = StructuralEstimateParams

    def run(self, **inputs: Any) -> dict[str, Any]:
        self.validate_inputs(inputs)
        from ruyso_app.structural.estimate import Options, estimate
        from ruyso_app.structural.model import MappedStructure

        mapped = inputs["model"]
        if not isinstance(mapped, MappedStructure):
            raise ValueError(f"{self.node_type}: wire a structural_map node into 'model'.")
        p = self.params
        opts = Options(
            seed=p.seed, ci_level=p.ci_level, point_estimate=p.point_estimate,
            optimizer=p.optimizer, max_iter=p.max_iter, n_starts=p.n_starts,
            chains=p.chains, draws=p.draws, tune=p.tune, thin=p.thin,
            target_accept=p.target_accept, max_treedepth=p.max_treedepth,
            walkers=p.walkers, stretch_a=p.stretch_a,
        )
        priors = _json_dict(self.node_type, "priors", p.priors)
        return estimate(mapped, inputs["df"], p.method, priors, opts)
