"""The Documentation tab shows the booklet for the selected node."""

from __future__ import annotations

from PySide6.QtCore import QUrl

import ruyso_app.nodes
from ruyso_app.core.registry import NodeRegistry
from ruyso_app.ui import help_panel
from ruyso_app.ui.help_panel import HelpPanel, docs_root, section
from ruyso_app.ui.main_window import MainWindow
from ruyso_app.ui.node_factory import qt_type_for


def test_every_node_has_a_section_on_its_family_page():
    NodeRegistry.discover_package(ruyso_app.nodes)
    root = docs_root()
    missing = []
    for node_type, cls in NodeRegistry.all().items():
        if not cls.__module__.startswith("ruyso_app.nodes"):
            continue  # registered by another test
        page = root / "nodes" / f"{cls.category}.md"
        found = page.is_file() and section(page.read_text(encoding="utf-8"), node_type)
        if not found or "<!-- gen: node" not in found:
            missing.append(node_type)
    assert not missing


def test_a_section_stops_at_the_next_heading_as_high():
    text = "# Page\n## A\n### `x`\nabout x\n```\n# not a heading\n```\n### `y`\nabout y\n## B\n"
    assert section(text, "x") == "### `x`\nabout x\n```\n# not a heading\n```"
    assert section(text, "a").endswith("about y")
    assert section(text, "nowhere") is None


def test_the_selected_node_is_documented_and_nothing_selected_shows_contents(qapp):
    window = MainWindow()
    graph = window._graph
    view = window._pipeline_page.help
    plot = graph.create_node(qt_type_for("matplotlib_plot"), name="plot")
    window._select_only(plot)
    assert view._where[1] == "matplotlib_plot"
    assert "all-purpose chart" in view.view.toPlainText()

    view.open(view.root / "guide/glossary.md")  # reading something else...
    window._on_selection_changed()  # ...a run re-announces the same selection
    assert view._where[0].name == "glossary.md"

    graph.clear_selection()
    window._on_selection_changed()
    assert view._where == (view.root / "README.md", "")
    window.close()


def test_links_stay_in_the_panel_unless_they_leave_the_booklet(qapp, monkeypatch):
    opened = []
    monkeypatch.setattr(help_panel.QDesktopServices, "openUrl", lambda url: opened.append(url.toString()))
    view = HelpPanel()
    view.show_node("drop_na", "transform")
    view._follow(QUrl("../guide/glossary.md#glossary"))
    assert view._where == (view.root / "guide/glossary.md", "glossary")
    view.back()
    assert view._where[1] == "drop_na"

    view._follow(QUrl("../../examples/tutorials/cities.csv"))
    view._follow(QUrl("https://example.org/"))
    assert opened == [
        help_panel.ONLINE + "examples/tutorials/cities.csv", "https://example.org/",
    ]


def test_help_menu_opens_the_documentation_tab(qapp):
    window = MainWindow()
    page = window._pipeline_page
    page.bottom_tabs.setVisible(False)  # Preferences: no run log
    menu = next(a.menu() for a in window.menuBar().actions() if a.text() == "Help")
    next(a for a in menu.actions() if a.text() == "Tutorials").trigger()
    assert page.bottom_tabs.isVisibleTo(window)
    assert page.bottom_tabs.currentWidget() is page.help
    assert page.help._where[1] == "learn-by-doing"
    window.close()
