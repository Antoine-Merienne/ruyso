"""
The Structural Model tab and the structural nodes' Options-panel tables.
"""

import json

from PySide6.QtWidgets import QComboBox, QDoubleSpinBox

from ruyso_app.engine.serialization import save_document
from ruyso_app.ui import render_queue
from ruyso_app.ui.graph_bridge import canvas_to_pipeline
from ruyso_app.ui.main_window import MainWindow
from ruyso_app.ui.node_factory import qt_type_for


def test_creating_a_structural_node_opens_its_tab_and_deleting_it_hides_it(qapp):
    window = MainWindow()
    graph = window._canvas.graph
    node = graph.create_node(qt_type_for("structural_model"), name="eqs")
    assert window._tab_bar.is_tab_visible("structural")
    assert window.current_tab() == "structural"
    page = window._structural_page
    assert page.current_node() is node
    assert page.editor().toPlainText() == node.get_property("equations")

    graph.delete_node(node)
    qapp.processEvents()  # the page re-lists nodes on the next turn
    assert not window._tab_bar.is_tab_visible("structural")
    assert window.current_tab() == "pipeline"
    window.close()


def test_editing_writes_the_param_and_reports_parse_errors(qapp):
    window = MainWindow()
    graph = window._canvas.graph
    node = graph.create_node(qt_type_for("structural_model"), name="eqs")
    page = window._structural_page

    page.editor().setPlainText("q = a + b*p + e1\np = c + d*q + e2")
    page._commit()  # what the typing pause / focus-out does
    assert node.get_property("equations") == "q = a + b*p + e1\np = c + d*q + e2"
    assert "2 equations" in page._status.text()
    assert page._symbols.rowCount() == 8  # q a b p c d, then the error terms e1 e2
    render_queue.queue().wait_idle()
    assert page._preview.pixmap() is not None and not page._preview.pixmap().isNull()

    page.editor().setPlainText("y = a*exp(e)")
    page._commit()
    assert "must be added" in page._status.text()

    # An edit made elsewhere (the Options panel's code box) shows up here.
    node.set_property("equations", "y = k + e")
    assert page.editor().toPlainText() == "y = k + e"
    window.close()


def test_loading_a_document_does_not_switch_to_the_tab(qapp, tmp_path):
    window = MainWindow()
    graph = window._canvas.graph
    graph.create_node(qt_type_for("example_data"), name="data")
    graph.create_node(qt_type_for("structural_model"), name="eqs")
    path = tmp_path / "s.json"
    save_document(canvas_to_pipeline(graph), str(path))
    window.close()

    other = MainWindow()
    other._open_pipeline_file(str(path))
    assert other._tab_bar.is_tab_visible("structural")
    assert other.current_tab() == "pipeline"
    other.close()


def test_map_and_prior_tables_follow_the_upstream_model(qapp):
    window = MainWindow()
    graph = window._canvas.graph
    data = graph.create_node(qt_type_for("example_data"), name="data")
    data.set_property("dataset", "sklearn/iris")
    eqs = graph.create_node(qt_type_for("structural_model"), name="eqs")
    mapper = graph.create_node(qt_type_for("structural_map"), name="map")
    est = graph.create_node(qt_type_for("structural_estimate"), name="est")
    data.set_output(0, mapper.input(0))
    eqs.set_output(0, mapper.input(1))
    data.set_output(0, est.input(0))
    mapper.set_output(0, est.input(1))
    mapper.set_property("mapping", json.dumps({"y": "sepal length (cm)", "x": "sepal width (cm)"}))

    from ruyso_app.engine.scheduler import PipelineScheduler

    outputs, errors = PipelineScheduler().run(canvas_to_pipeline(graph))
    assert not errors
    window._last_outputs = outputs
    window._tab_bar.set_current_key("pipeline")

    window._select_only(mapper)
    panel = window._options
    rows = panel._field_widgets["mapping"].widget().findChildren(QComboBox)
    assert len(rows) == 4  # y alpha beta x
    assert "‹parameter›" in [rows[0].itemText(i) for i in range(rows[0].count())]

    est.set_property("method", "nuts")
    window._select_only(est)
    priors = panel._field_widgets["priors"]
    dists = [c for c in priors.findChildren(QComboBox)]
    assert len(dists) == 3  # alpha beta sigma_e
    dists[1].setCurrentText("normal")
    panel.flush_recompute()
    stored = json.loads(est.get_property("priors"))
    assert stored["beta"]["dist"] == "normal"
    assert stored["beta"]["b"] == 10.0  # the distribution's default scale
    assert len(priors.findChildren(QDoubleSpinBox)) == 6
    window.close()
