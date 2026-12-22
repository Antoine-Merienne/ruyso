"""The Figures tab steps through the run's plots, RStudio-style."""

from __future__ import annotations

from matplotlib.figure import Figure

from ruyso_app.engine.scheduler import RunReport
from ruyso_app.ui import render_queue
from ruyso_app.ui.figures_panel import FiguresPanel
from ruyso_app.ui.main_window import MainWindow
from ruyso_app.ui.node_factory import qt_type_for


def _figure() -> Figure:
    figure = Figure(figsize=(6, 4))
    figure.add_subplot().plot([1, 2, 3])
    return figure


def test_arrows_step_through_and_the_shown_figure_survives_a_rerun(qapp):
    panel = FiguresPanel()
    assert panel.figure() is None and panel._count.text() == "No figures"
    a, b = _figure(), _figure()
    panel.set_figures([("1", "Scatter", a), ("2", "Bars", b)])
    assert (panel._count.text(), panel._title.text()) == ("1 of 2", "Scatter")
    assert not panel._prev.isEnabled() and panel._next.isEnabled()

    panel._next.click()
    assert (panel._count.text(), panel.figure()) == ("2 of 2", b)
    assert not panel._next.isEnabled()

    fresh = _figure()  # a re-run builds new figures and may reorder them
    panel.set_figures([("2", "Bars", fresh), ("1", "Scatter", a)])
    assert (panel.current_node(), panel._count.text()) == ("2", "1 of 2")
    panel.show_node("1")
    assert panel.figure() is a


def test_the_shown_figure_is_drawn_on_the_render_thread(qapp):
    panel = FiguresPanel()
    panel.resize(500, 300)
    panel.show()
    panel.set_figures([("1", "Scatter", _figure())])
    assert render_queue.queue().wait_idle()
    assert panel.plate.pixmap is not None and not panel.plate.pixmap.isNull()
    panel.close()


def test_a_run_fills_the_tab_in_reading_order_and_selection_follows(qapp):
    window = MainWindow()
    graph = window._graph
    right = graph.create_node(qt_type_for("matplotlib_plot"), name="right", pos=[400, 0])
    left = graph.create_node(qt_type_for("matplotlib_plot"), name="left", pos=[0, 0])
    window._on_run_succeeded(
        RunReport(outputs={"right": {"figure": _figure()}, "left": {"figure": _figure()}})
    )
    panel = window._pipeline_page.figures
    assert [name for _, name, _ in panel._items] == ["left", "right"]
    window._select_only(right)
    assert panel._title.text() == "right"
    graph.delete_node(right, push_undo=False)
    assert [name for _, name, _ in panel._items] == ["left"]
    assert left.id == panel.current_node()
    window.close()
