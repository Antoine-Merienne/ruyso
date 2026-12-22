"""Selecting a node must never open a window, even for an instant.

A widget made visible before it has a parent opens as a window of its
own; when it is then put in its row, that window closes, and on macOS
the focus goes with it -- to another application. That is how clicking
a web loader or a structural_estimate sent people out of the app."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QApplication

from ruyso_app.engine.scheduler import PipelineScheduler
from ruyso_app.ui.graph_bridge import canvas_to_pipeline
from ruyso_app.ui.main_window import MainWindow
from ruyso_app.ui.node_factory import core_node_types_by_category, qt_type_for

TUTORIALS = Path(__file__).parents[2] / "examples" / "tutorials"


class _Windows(QObject):
    def __init__(self, main):
        super().__init__()
        self.main, self.shown = main, []

    def eventFilter(self, obj, event):  # noqa: N802 - Qt override
        if event.type() == QEvent.Show and obj.isWidgetType() and obj.isWindow() and obj is not self.main:
            self.shown.append(type(obj).__name__)
        return False


@pytest.fixture
def window(qapp):
    window = MainWindow()
    window.show()
    spy = _Windows(window)
    qapp.installEventFilter(spy)
    yield window, spy
    qapp.removeEventFilter(spy)
    window.close()


def _select(window, spy, node):
    spy.shown.clear()
    window._select_only(node)
    QApplication.processEvents()
    return list(spy.shown)


def test_a_loader_reading_a_web_address(window):
    window, spy = window
    for node_type in core_node_types_by_category()["loading"]:
        node = window._graph.create_node(qt_type_for(node_type), name=node_type)
        for prop in ("filepath", "url"):
            if node.has_property(prop):
                node.set_property(prop, "https://example.org/data.csv", push_undo=False)
        assert _select(window, spy, node) == [], node_type


def test_a_structural_estimate_with_priors(window):
    window, spy = window
    window._open_pipeline_file(str(TUTORIALS / "8_structural_model.json"))
    window._on_run_succeeded(PipelineScheduler().run(canvas_to_pipeline(window._graph)))
    estimate = next(
        n for n in window._graph.all_nodes() if type(n).CORE_NODE_TYPE == "structural_estimate"
    )
    estimate.set_property("method", "map_laplace", push_undo=False)
    priors = {p: {"dist": "normal", "a": 0, "b": 1} for p in ("a", "b", "sigma_e")}
    estimate.set_property("priors", json.dumps(priors), push_undo=False)
    assert _select(window, spy, estimate) == []
