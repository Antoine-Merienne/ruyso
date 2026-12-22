"""The booklet in ``Documentation/`` must describe the app as it is."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

REPO = Path(__file__).resolve().parents[2]
DOCS = REPO / "Documentation"
TUTORIALS = sorted((REPO / "examples/tutorials").glob("*.json"))


def test_every_node_setting_and_link_is_documented():
    """In a process of its own: other tests register nodes of their own."""
    done = subprocess.run(
        [sys.executable, str(DOCS / "build.py"), "--check"],
        cwd=REPO, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"},
    )
    assert done.returncode == 0, done.stdout + done.stderr


def test_every_menu_entry_is_documented(qapp):
    from ruyso_app.ui.main_window import MainWindow

    page = (DOCS / "features.md").read_text(encoding="utf-8")
    window = MainWindow()
    missing = []

    def walk(menu) -> None:
        if menu.title() == "Open Recent":  # lists files
            return
        for action in menu.actions():
            if action.menu():
                walk(action.menu())
            elif action.text() and action.text().replace("&", "").replace("...", "…") not in page:
                missing.append(action.text())

    for top in window.menuBar().actions():
        walk(top.menu())
    window.close()
    assert not missing, f"not in features.md: {missing}"


def test_every_preference_is_documented():
    from ruyso_app.ui.preferences_dialog import PAGES

    text = (DOCS / "panels/preferences.md").read_text(encoding="utf-8")
    missing = [p.title for p in PAGES if f"\n## {p.title}\n" not in text]
    missing += [f.label for p in PAGES for f in p.fields if f"**{f.label}**" not in text]
    assert not missing, f"not in preferences.md: {missing}"


@pytest.mark.parametrize("path", TUTORIALS, ids=lambda p: p.stem)
def test_tutorial_pipeline_runs(path, tmp_path, monkeypatch):
    import ruyso_app.nodes
    from ruyso_app.core.registry import NodeRegistry
    from ruyso_app.engine.scheduler import PipelineScheduler
    from ruyso_app.engine.serialization import graph_from_dict

    NodeRegistry.discover_package(ruyso_app.nodes)
    text = path.read_text(encoding="utf-8").replace(
        "examples/tutorials/", TUTORIALS[0].parent.as_posix() + "/"
    )
    monkeypatch.chdir(tmp_path)  # one of them exports a file
    report = PipelineScheduler().run(graph_from_dict(json.loads(text)))
    assert not report.errors and not report.blocked
    page = DOCS / "guide/tutorials" / f"{path.stem.replace('_', '-')}.md"
    assert path.name in page.read_text(encoding="utf-8")
