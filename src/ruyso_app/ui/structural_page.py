"""
The Structural Model tab: write a ``structural_model`` node's equations.

Shown while at least one such node exists (``MainWindow`` toggles the tab
from :attr:`StructuralPage.availability_changed`). The page holds no state
of its own: the equations are the node's ``equations`` param, written back
with ``set_property`` -- so they are saved with the pipeline and undoable --
after a pause in typing or when the editor loses focus.

Beside the editor: the equations as typeset maths, the symbols found, and
the parse error (with its line) when there is one. Parsing runs here, on
the GUI thread (it is milliseconds); typesetting is matplotlib work, so it
goes through ``render_queue`` and ``figure_guard`` like every plot.
"""

from __future__ import annotations

from typing import Any

from NodeGraphQt import BaseNode
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QScrollArea,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ruyso_app.ui import theme

NODE_TYPE = "structural_model"
#: Pause in typing before the equations are written to the node.
COMMIT_MS = 500
_SYNTAX_HELP = (
    "One equation per line: <b>lhs = rhs + e</b>. Error terms are named e, e1, e_x, eps… or u…; "
    "^ is a power; functions: exp log sqrt abs sin cos tanh, lag(x, k); # starts a comment. "
    "Which symbol is a column and which a parameter is set in the <b>structural_map</b> node."
)


class _Editor(QPlainTextEdit):
    focus_lost = Signal()

    def focusOutEvent(self, event: Any) -> None:  # noqa: N802 - Qt override
        super().focusOutEvent(event)
        self.focus_lost.emit()


def _render_equations(payload: tuple[list[str], str, float]) -> bytes:
    """Render-thread half: typeset LaTeX lines to transparent PNG data."""
    import io

    from matplotlib.figure import Figure

    from ruyso_app.core.figure_lock import figure_guard

    lines, color, ratio = payload
    with figure_guard():
        figure = Figure(figsize=(6.0, 0.45 * len(lines) + 0.1), dpi=100 * ratio)
        for i, line in enumerate(lines):
            figure.text(0.0, 1 - (i + 0.5) / len(lines), f"${line}$", fontsize=15, color=color, va="center")
        buffer = io.BytesIO()
        figure.savefig(buffer, format="png", transparent=True, bbox_inches="tight", pad_inches=0.08)
        return buffer.getvalue()


class StructuralPage(QWidget):
    """Edit the equations of the chosen ``structural_model`` node."""

    #: True while the canvas holds at least one structural_model node.
    availability_changed = Signal(bool)

    def __init__(self, graph: Any, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._graph = graph
        self._node: BaseNode | None = None
        self._available = False
        self._render_payload: tuple | None = None

        self._picker = QComboBox()
        self._picker.currentIndexChanged.connect(self._on_pick)
        help_label = QLabel(_SYNTAX_HELP)
        help_label.setWordWrap(True)
        help_label.setStyleSheet(f"color: {theme.muted_text_color()};")

        self._editor = _Editor()
        self._editor.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
        self._editor.setPlaceholderText("y = alpha + beta*x + e")
        self._editor.textChanged.connect(self._timer_restart)
        self._editor.focus_lost.connect(self._commit)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(COMMIT_MS)
        self._timer.timeout.connect(self._commit)

        self._status = QLabel()
        self._status.setWordWrap(True)
        self._status.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self._preview = QLabel()
        self._preview.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        preview_scroll = QScrollArea()
        preview_scroll.setWidgetResizable(True)
        preview_scroll.setWidget(self._preview)

        self._symbols = QTableWidget(0, 3)
        self._symbols.setHorizontalHeaderLabels(["Symbol", "Equations", "Kind"])
        self._symbols.verticalHeader().setVisible(False)
        self._symbols.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._symbols.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        left = QWidget()
        left_box = QVBoxLayout(left)
        left_box.setContentsMargins(0, 0, 0, 0)
        left_box.addWidget(self._editor, 1)
        left_box.addWidget(self._status)
        right = QSplitter(Qt.Vertical)
        right.addWidget(preview_scroll)
        right.addWidget(self._symbols)
        split = QSplitter(Qt.Horizontal)
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)

        top = QHBoxLayout()
        top.addWidget(QLabel("Model"))
        top.addWidget(self._picker, 1)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.addLayout(top)
        layout.addWidget(help_label)
        layout.addWidget(split, 1)

        graph.node_created.connect(lambda *_a: self.refresh_nodes())
        # Deferred: the deleted nodes may still be listed while the signal fires.
        graph.nodes_deleted.connect(lambda *_a: QTimer.singleShot(0, self.refresh_nodes))
        graph.property_changed.connect(self._on_property_changed)
        from ruyso_app.ui import render_queue

        render_queue.queue().rendered.connect(self._on_rendered)

    # -- which node -------------------------------------------------------

    def current_node(self) -> BaseNode | None:
        return self._node

    def editor(self) -> QPlainTextEdit:
        return self._editor

    def _structural_nodes(self) -> list[BaseNode]:
        return [n for n in self._graph.all_nodes() if getattr(type(n), "CORE_NODE_TYPE", None) == NODE_TYPE]

    def refresh_nodes(self) -> None:
        """Re-list the structural_model nodes; keep the current one if it survives."""
        try:
            nodes = self._structural_nodes()
        except RuntimeError:  # graph torn down
            return
        if self._node not in nodes:
            self._show(nodes[0] if nodes else None)
        self._picker.blockSignals(True)
        self._picker.clear()
        for node in nodes:
            self._picker.addItem(node.name(), node.id)
        if self._node is not None:
            self._picker.setCurrentIndex(self._picker.findData(self._node.id))
        self._picker.blockSignals(False)
        if bool(nodes) != self._available:
            self._available = bool(nodes)
            self.availability_changed.emit(self._available)

    def show_node(self, node: BaseNode) -> None:
        """Edit ``node`` (a structural_model node on the canvas)."""
        self._show(node)
        self.refresh_nodes()

    def _on_pick(self, index: int) -> None:
        node_id = self._picker.itemData(index)
        node = next((n for n in self._structural_nodes() if n.id == node_id), None)
        if node is not None and node is not self._node:
            self._show(node)

    def _show(self, node: BaseNode | None) -> None:
        self._commit()
        self._node = node
        self._editor.blockSignals(True)
        self._editor.setPlainText(node.get_property("equations") if node is not None else "")
        self._editor.blockSignals(False)
        self._editor.setEnabled(node is not None)
        self._analyse()

    # -- editing ----------------------------------------------------------

    def _timer_restart(self) -> None:
        self._timer.start()

    def _commit(self) -> None:
        """Write the editor's text to the node, if it changed."""
        self._timer.stop()
        node = self._node
        if node is None:
            return
        text = self._editor.toPlainText()
        try:
            if node.get_property("equations") != text:
                node.set_property("equations", text)
        except RuntimeError:  # node deleted under us
            return
        self._analyse()

    def _on_property_changed(self, node: Any, name: str, value: Any) -> None:
        try:
            if name == "name" and getattr(type(node), "CORE_NODE_TYPE", None) == NODE_TYPE:
                self.refresh_nodes()
            if node is not self._node or name not in ("equations", "errors"):
                return
            if name == "equations" and not self._editor.hasFocus() and value != self._editor.toPlainText():
                self._editor.blockSignals(True)
                self._editor.setPlainText(value)
                self._editor.blockSignals(False)
            self._analyse()
        except RuntimeError:  # teardown
            return

    # -- feedback ---------------------------------------------------------

    def showEvent(self, event: Any) -> None:  # noqa: N802 - Qt override
        super().showEvent(event)
        self._analyse()  # re-typeset in the current theme's text colour

    def _analyse(self) -> None:
        """Parse the editor text; fill the status line, symbol table and preview."""
        self._symbols.setRowCount(0)
        text = self._editor.toPlainText()
        if self._node is None:
            self._set_status("", ok=True)
            self._preview.clear()
            return
        from ruyso_app.structural.model import StructuralError, parse

        try:
            spec = parse(text, self._node.get_property("errors"))
        except StructuralError as exc:
            self._set_status(str(exc), ok=False)
            self._preview.clear()
            return
        n_eq = len(spec.equations)
        self._set_status(
            f"{n_eq} equation{'s' if n_eq != 1 else ''}, {len(spec.symbols)} symbols, "
            f"{self._node.get_property('errors')} errors",
            ok=True,
        )
        self._fill_symbols(spec)
        self._typeset(spec)

    def _set_status(self, text: str, ok: bool) -> None:
        colour = theme.muted_text_color() if ok else "#d64545"
        self._status.setStyleSheet(f"color: {colour};")
        self._status.setText(text)

    def _fill_symbols(self, spec: Any) -> None:
        lagged = {base for base, _k in spec.lags.values()}
        rows: list[tuple[str, str, str]] = []
        for sym in spec.symbols:
            lines = [
                str(i + 1)
                for i, eq in enumerate(spec.equations)
                if any(s.name == sym or spec.lags.get(s.name, ("",))[0] == sym for s in (eq.lhs.free_symbols | eq.rhs.free_symbols))
            ]
            rows.append((sym, ", ".join(lines), "lagged" if sym in lagged else ""))
        rows += [(eq.error, str(i + 1), "error term") for i, eq in enumerate(spec.equations) if eq.error]
        self._symbols.setRowCount(len(rows))
        for r, cells in enumerate(rows):
            for c, value in enumerate(cells):
                self._symbols.setItem(r, c, QTableWidgetItem(value))

    def _typeset(self, spec: Any) -> None:
        import sympy as sp

        shown = {sp.Symbol(name, real=True): sp.Symbol(f"{base}_{{t-{k}}}") for name, (base, k) in spec.lags.items()}
        lines = []
        for eq in spec.equations:
            line = f"{sp.latex(eq.lhs.xreplace(shown))} = {sp.latex(eq.rhs.xreplace(shown))}"
            if eq.error:  # appended, so it stays last rather than sorted to the front
                name = "epsilon" + eq.error[3:] if eq.error.startswith("eps") and not eq.error.startswith("epsilon") else eq.error
                line += f" + {sp.latex(sp.Symbol(name))}"
            lines.append(line)
        from ruyso_app.ui import render_queue

        self._render_payload = (lines, theme.current_theme().text_color, float(self.devicePixelRatioF()))
        render_queue.queue().submit(("structural-page", id(self)), self._render_payload, _render_equations)

    def _on_rendered(self, key: Any, payload: Any, result: Any) -> None:
        if key != ("structural-page", id(self)) or payload is not self._render_payload:
            return
        try:
            if result is None:
                self._preview.setText("(these equations cannot be typeset)")
                return
            from PySide6.QtGui import QImage, QPixmap

            pixmap = QPixmap.fromImage(QImage.fromData(result, "PNG"))
            pixmap.setDevicePixelRatio(payload[2])
            self._preview.setPixmap(pixmap)
        except RuntimeError:  # page torn down while the render was in flight
            return
