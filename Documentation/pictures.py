"""
Draw every picture in the documentation: ``build.py --images``.

``images/nodes/<grapher>.png``      what each chart looks like, from ``CHARTS``
``images/tutorials/<name>.png``     the canvas of each ``examples/tutorials/*.json``
``images/screens/<name>.png``       the other panels, from ``draw_screens``

A new grapher needs an entry in ``CHARTS``; a new panel, one in ``draw_screens``.
The app runs offscreen, in its light theme, against a throwaway settings folder.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["RUYSO_CONFIG_DIR"] = tempfile.mkdtemp()

from ruyso_app.core.registry import NodeRegistry  # noqa: E402

TUTORIALS = Path("examples/tutorials")


def run(node_type: str, _params: dict | None = None, **inputs):
    """One node's outputs, straight from its ``run()``."""
    return NodeRegistry.get(node_type)(_params or {}).run(**inputs)


def example(name: str):
    return run("example_data", {"dataset": name})["df"]


class Data:
    """The inputs the charts draw, each prepared by real nodes."""

    def __init__(self) -> None:
        measures = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
        self.tips = example("seaborn/tips")
        self.penguins = run("drop_na", {"columns": ["sex", *measures]}, df=example("seaborn/penguins"))["df"]
        self.iris = example("sklearn/iris")
        numeric = run("column_filter", {"columns": ["sex", *measures]}, df=self.penguins)["df"]
        self.split = run("train_test_split", {"target_column": "sex"}, df=numeric)
        train = {"X_train": self.split["X_train"], "y_train": self.split["y_train"]}
        self.classifier = run("logistic_regression_fit", {"max_iter": 5000}, **train)["model"]
        weights = run("column_filter", {"columns": measures}, df=self.penguins)["df"]
        self.weights = run("train_test_split", {"target_column": "body_mass_g"}, df=weights)
        self.regressor = run(
            "linear_regression_fit", X_train=self.weights["X_train"], y_train=self.weights["y_train"]
        )["model"]
        self.pca = run("pca", df=weights)
        co2 = run("reset_index", {"drop": False, "index_name": "date"}, df=example("statsmodels/co2"))["df"]
        co2 = run(
            "resample_datetime",
            {"datetime_column": "date", "rule": "MS", "fill": "interpolate_linear"}, df=co2,
        )["df"]
        self.co2 = run("tail", {"n": 180}, df=co2)["df"]
        seasonal = {"seasonal": True, "D": 1, "Q": 1, "d": 1, "q": 1, "trend": "n", "forecast_periods": 24}
        self.arima = run("arima", {"column": "co2", **seasonal}, df=self.co2)["model"]
        macro = run(
            "combine_datetime", {"mapping": json.dumps({"year": "year", "quarter": "quarter"})},
            df=example("statsmodels/macrodata"),
        )["df"]
        self.macro = macro
        growth = run("diff", {"columns": ["realgdp", "realcons", "realinv"], "replace": True}, df=macro)["df"]
        growth = growth.rename(columns=lambda c: c.replace("_diff_1", "")).dropna()
        self.var = run("var", {"variables": ["realgdp", "realcons", "realinv"], "lags": 2}, df=growth)["model"]
        cities = run("csv_loader", {"filepath": str(TUTORIALS / "cities.csv")})["df"]
        self.cities = self._map(cities)
        self.customers = self._map(self._around(cities))

    @staticmethod
    def _map(df):
        points = run("dataframe_to_geo", {"x_column": "longitude", "y_column": "latitude"}, df=df)["gdf"]
        return run("reproject", {"crs": "EPSG:2154"}, gdf=points)["gdf"]

    @staticmethod
    def _around(cities):
        """Invented points scattered around each city, more around the larger ones."""
        import numpy as np

        rng = np.random.default_rng(0)
        rows = cities.loc[cities.index.repeat(cities["population_thousands"] // 4)].copy()
        rows["longitude"] += rng.normal(0, 0.45, len(rows))
        rows["latitude"] += rng.normal(0, 0.35, len(rows))
        return rows.reset_index(drop=True)


_FLIPPER = {"x": "flipper_length_mm", "y": "body_mass_g"}

#: grapher -> (settings, inputs). One entry per grapher node.
CHARTS = {
    "matplotlib_plot": lambda d: ({**_FLIPPER, "color_by": "species", "colormap": "tab10"}, {"df": d.penguins}),
    "regression_plot": lambda d: (
        {**_FLIPPER, "method": "linear", "color_by": "species", "show_points": True}, {"df": d.penguins}),
    "box_plot": lambda d: (
        {"category_column": "day", "value_column": "total_bill", "color_by": "time"}, {"df": d.tips}),
    "histogram_plot": lambda d: (
        {"value_column": "flipper_length_mm", "mode": "both", "color_by": "species"}, {"df": d.penguins}),
    "heatmap_plot": lambda d: ({"x_column": "day", "y_column": "time", "colormap": "Blues"}, {"df": d.tips}),
    "pie_chart": lambda d: ({"column": "species", "style": "doughnut"}, {"df": d.penguins}),
    "heatmap_1d": lambda d: ({"column": "co2", "columns_per_row": 12, "fig_height": 3.4}, {"df": d.co2}),
    "density_2d": lambda d: (
        {"x": "bill_length_mm", "y": "bill_depth_mm", "color_by": "species", "colormap": "tab10"}, {"df": d.penguins}),
    "autocorrelogram": lambda d: ({"column": "co2", "max_lag": 36}, {"df": d.co2}),
    "table_viewer": lambda d: (
        {"style": "three_line", "fig_height": 2.4, "decimals": 1},
        {"df": run("aggregate", {"by": ["species"], "columns": ["body_mass_g"],
                                 "functions": ["mean", "min", "max"]}, df=d.penguins)["df"]}),
    "time_series_plot": lambda d: ({"x_column": "date", "y_column": "co2"}, {"df": d.co2}),
    "multivariate_timeseries_plot": lambda d: (
        {"datetime_column": "datetime", "variables": ["realgdp", "realcons", "unemp"], "layout": "grid"},
        {"df": d.macro}),
    "forecast_plot": lambda d: ({"history_window": 72}, {"model": d.arima}),
    "var_acorr_plot": lambda d: ({}, {"model": d.var}),
    "irf_plot": lambda d: ({}, {"model": d.var}),
    "confusion_matrix_plot": lambda d: ({}, d.scoring),
    "roc_curve_plot": lambda d: ({}, d.scoring),
    "precision_recall_plot": lambda d: ({}, d.scoring),
    "det_curve_plot": lambda d: ({}, d.scoring),
    "calibration_curve_plot": lambda d: ({"n_bins": 5}, d.scoring),
    "learning_curve_plot": lambda d: (
        {}, {"model": d.classifier, "X": d.split["X_train"], "y": d.split["y_train"]}),
    "qq_plot": lambda d: (
        {}, {"model": d.regressor, "X": d.weights["X_test"], "y": d.weights["y_test"]}),
    "pca_scree_plot": lambda d: ({"show_kaiser_line": True}, {"variance": d.pca["variance"]}),
    "pca_corr_circle": lambda d: ({}, {"loadings": d.pca["loadings"], "variance": d.pca["variance"]}),
    "geo_plot": lambda d: (
        {"color_by": "population_thousands", "size_by": "population_thousands", "size_min": 30, "size_max": 600},
        {"gdf": d.cities}),
    "geo_density": lambda d: (
        {"kind": "hexbin", "gridsize": 24},
        {"gdf": d.customers, "boundary": run("geometry_op", {"operation": "convex_hull"}, gdf=run(
            "geo_dissolve", gdf=d.customers)["gdf"])["gdf"]}),
}


def draw_charts(folder: Path) -> None:
    from ruyso_app.ui.node_preview import figure_to_png_bytes

    data = Data()
    data.scoring = {"model": data.classifier, "X": data.split["X_test"], "y": data.split["y_test"]}
    folder.mkdir(parents=True, exist_ok=True)
    for name, recipe in CHARTS.items():
        settings, inputs = recipe(data)
        figure = run(name, settings, **inputs)["figure"]
        (folder / f"{name}.png").write_bytes(figure_to_png_bytes(figure, width_px=720))
        print("chart", name)


def _spin(ms: int) -> None:
    from PySide6.QtCore import QEventLoop, QTimer

    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def _settle() -> None:
    from ruyso_app.ui import render_queue

    _spin(400)
    render_queue.queue().wait_idle()
    _spin(400)


def _open(window, name: str, selected: str | None) -> None:
    """Open a tutorial, run it and frame the whole canvas."""
    window._open_pipeline_file(str(TUTORIALS / f"{name}.json"))
    window._on_run_pipeline()
    for _ in range(240):  # up to a minute: the forecast is the slow one
        _spin(250)
        if window._worker is None or not window._worker.isRunning():
            break
    _settle()
    graph = window._graph
    graph.select_all()
    graph.fit_to_selection()
    graph.set_zoom(graph.get_zoom() - 0.15)
    graph.clear_selection()
    if selected:
        graph.get_node_by_name(selected).set_selected(True)
    window._on_selection_changed()
    _settle()


#: tutorial -> the node whose settings the picture shows
SELECTED = {
    "1_first_chart": "Scatter", "2_clean_a_file": "Sales file", "3_compare_groups": "Compare",
    "4_predict": "Split", "5_find_groups": "Three groups", "6_forecast": "ARIMA", "7_map": "Bubble map",
    "8_structural_model": "Estimate",
}


def draw_tutorials(window, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for path in sorted(TUTORIALS.glob("*.json")):
        _open(window, path.stem, SELECTED[path.stem])
        window.grab().save(str(folder / f"{path.stem}.png"))
        print("tutorial", path.stem)


def draw_screens(window, folder: Path) -> None:
    from ruyso_app.engine import settings
    from ruyso_app.ui.preferences_dialog import PreferencesDialog

    folder.mkdir(parents=True, exist_ok=True)

    def shoot(widget, name: str) -> None:
        widget.grab().save(str(folder / f"{name}.png"))
        print("screen", name)

    _open(window, "1_first_chart", None)
    window._tab_bar.set_current_key("table")
    _spin(200)
    steps = window._table_page._nav
    steps.setCurrentRow(1)
    _settle()
    shoot(window, "table")

    window._tab_bar.set_current_key("dashboard")
    page = window._dashboard_page
    heading = page.add_text_item(is_title=True)
    state = heading.capture_state()
    state |= {"text": "Penguin bills by species", "width": 460}
    heading.apply_state(state)
    figure = page._selected_figures() or [b for b in page.blocks() if hasattr(b, "export_node_id")]
    figure[0].setPos(0, 70)
    heading.setPos(0, 0)
    note = page.add_text_item()
    note.apply_state({**note.capture_state(), "text": "Gentoo: long, shallow bills", "width": 200})
    note.setPos(400, 260)
    page._select_only(figure[0])
    _settle()
    page._view.centerOn(figure[0])
    _settle()
    shoot(window, "dashboard")

    _open(window, "8_structural_model", "Equation")
    window._tab_bar.set_current_key("structural")
    _settle()
    shoot(window, "structural")

    window._tab_bar.set_current_key("pipeline")
    _open(window, "4_predict", "Split")
    window._pipeline_page.show_help()
    window._pipeline_page._vertical.setSizes([300, 520])
    _settle()
    shoot(window, "help")
    _open(window, "5_find_groups", "Check")
    window._pipeline_page.show_figures()
    window._pipeline_page._vertical.setSizes([300, 520])
    _settle()
    shoot(window, "figures")
    window._pipeline_page._vertical.setSizes([680, 160])
    window._pipeline_page.bottom_tabs.setCurrentIndex(0)

    _open(window, "7_map", "Cities")
    window._graph.get_node_by_name("Cities").set_property("filepath", "Desktop/citties.csv")
    window._on_selection_changed()  # the form does not watch the node
    window._on_run_pipeline()
    _spin(1500)
    _settle()
    window._pipeline_page.show_problems()
    _spin(300)
    shoot(window, "problems")

    settings.set("general.confirm_on_close", True)  # as a new user sees it
    dialog = PreferencesDialog(window)
    dialog.show()
    _spin(300)
    shoot(dialog, "preferences")
    dialog.close()
    settings.set("general.confirm_on_close", False)


def draw_all(images: Path) -> None:
    from PySide6.QtWidgets import QApplication

    import ruyso_app.nodes
    from ruyso_app.engine import settings
    from ruyso_app.ui import theme
    from ruyso_app.ui.main_window import MainWindow

    NodeRegistry.discover_package(ruyso_app.nodes)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    settings.set("general.confirm_on_close", False)  # a prompt would wait for ever
    theme.set_theme_mode("light")
    theme.apply_to_app(app)

    exported = Path("sales_by_product.csv")  # what the second tutorial writes
    draw_charts(images / "nodes")
    window = MainWindow()
    window.resize(1400, 820)
    window.show()
    draw_tutorials(window, images / "tutorials")
    draw_screens(window, images / "screens")
    window.close()
    exported.unlink(missing_ok=True)
