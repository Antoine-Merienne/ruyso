"""
Tests for the structural-model nodes: structural_model -> structural_map
-> structural_estimate, run through the scheduler, plus predict on a
system.
"""

import json

import numpy as np
import pandas as pd
import pytest

import ruyso_app.nodes
from ruyso_app.core.registry import NodeRegistry
from ruyso_app.engine.graph import Connection, NodeSpec, PipelineGraph
from ruyso_app.engine.scheduler import PipelineScheduler
from ruyso_app.nodes.structural import StructuralEstimate, StructuralMap, StructuralModel
from ruyso_app.structural import PARAMETER

NodeRegistry.discover_package(ruyso_app.nodes)


def _graph(equations, mapping, method="mle", errors="normal", priors=None):
    g = PipelineGraph()
    g.add_node(NodeSpec(id="data", node_type="example_data", params={"dataset": "sklearn/iris"}))
    g.add_node(NodeSpec(id="eqs", node_type="structural_model", params={"equations": equations, "errors": errors}))
    g.add_node(NodeSpec(id="map", node_type="structural_map", params={"mapping": json.dumps(mapping)}))
    g.add_node(
        NodeSpec(
            id="est",
            node_type="structural_estimate",
            params={"method": method, "priors": json.dumps(priors or {}), "draws": 200, "tune": 200},
        )
    )
    g.add_node(NodeSpec(id="pred", node_type="predict", params={}))
    for src, sport, dst, dport in [
        ("data", "df", "map", "df"),
        ("eqs", "model", "map", "model"),
        ("data", "df", "est", "df"),
        ("map", "model", "est", "model"),
        ("data", "df", "pred", "df"),
        ("est", "model", "pred", "model"),
    ]:
        g.add_connection(Connection(source_node=src, source_port=sport, target_node=dst, target_port=dport))
    return g


_IRIS = {"y": "sepal length (cm)", "x": "sepal width (cm)"}


@pytest.mark.parametrize("method", ["mle", "nuts"])
def test_pipeline_runs_end_to_end(method):
    priors = {"beta": {"dist": "normal", "a": 0, "b": 1}}
    outputs, errors = PipelineScheduler().run(_graph("y = alpha + beta*x + e", _IRIS, method, priors=priors))
    assert not errors
    est = outputs["est"]
    assert list(est["params"]["parameter"]) == ["alpha", "beta", "sigma_e"]
    assert (est["trace"] is None) == (method == "mle")
    assert list(est["residuals"].columns) == ["sepal length (cm)_fitted", "sepal length (cm)_residual"]
    pred = outputs["pred"]["df"]["prediction"]
    np.testing.assert_allclose(pred, est["residuals"]["sepal length (cm)_fitted"])


def test_map_offers_symbols_and_estimate_offers_parameters():
    spec = StructuralModel({"equations": "y = alpha + beta*x + e"}).run()["model"]
    assert spec.ruyso_symbols == ["y", "alpha", "beta", "x"]
    df = pd.DataFrame({"y": [1.0, 2.0, 3.0], "x": [0.0, 1.0, 2.0]})
    mapping = json.dumps({"beta": PARAMETER})
    mapped = StructuralMap({"mapping": mapping}).run(df=df, model=spec)["model"]
    assert mapped.ruyso_parameters == ["alpha", "beta", "sigma_e"]


def test_wrong_upstream_model_is_explained():
    df = pd.DataFrame({"y": [1.0, 2.0]})
    with pytest.raises(ValueError, match="structural_model"):
        StructuralMap().run(df=df, model=object())
    with pytest.raises(ValueError, match="structural_map"):
        StructuralEstimate().run(df=df, model=object())
    with pytest.raises(ValueError, match="JSON"):
        StructuralEstimate({"priors": "{nope"}).run(df=df, model=object.__new__(_mapped_type()))


def _mapped_type():
    from ruyso_app.structural.model import MappedStructure

    return MappedStructure


def test_predict_writes_one_column_per_equation_of_a_system():
    from ruyso_app.nodes.model_ops import Predict

    rng = np.random.default_rng(0)
    x, z = rng.normal(size=(2, 300))
    e1, e2 = rng.normal(size=(2, 300)) * 0.3
    p = (2 - 10 + z - x + e2 - e1) / -2
    df = pd.DataFrame({"q": 10 - p + x + e1, "p": p, "x": x, "z": z})
    spec = StructuralModel({"equations": "q = a1 + b1*p + c1*x + e1\nq = a2 + b2*p + c2*z + e2"}).run()["model"]
    with pytest.raises(ValueError, match="dependent variable"):
        StructuralMap().run(df=df, model=spec)
    spec = StructuralModel({"equations": "q = a1 + b1*p + c1*x + e1\np = a2 + b2*q + c2*z + e2"}).run()["model"]
    mapped = StructuralMap().run(df=df, model=spec)["model"]
    fitted = StructuralEstimate().run(df=df, model=mapped)["model"]
    out = Predict({"keep_features": False}).run(df=df, model=fitted)["df"]
    assert list(out.columns) == ["prediction_q", "prediction_p"]
