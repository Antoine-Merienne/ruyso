"""
The Figures tab of the bottom strip: the pipeline's plots, one at a time.

Modelled on RStudio's Plots pane. Arrows in the top-left corner step
through every figure the last run drew, in the order the nodes read on
the canvas (left to right); "Zoom" opens the plot's own window and
"Export..." saves it. Selecting a plot node on the canvas brings its
figure to the front, so the pane follows what you are working on.

The picture is drawn on the shared render thread (``ui.render_queue``),
like the canvas cards, and only while the tab is on screen: a run with
twenty plots does not pay for twenty renders nobody is looking at.
"""

from __future__ import annotations

from typing import Any, Callable

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from ruyso_app.core.figure_lock import figure_guard
from ruyso_app.engine import settings
from ruyso_app.ui import render_queue, theme
from ruyso_app.ui.help_panel import pane_tool
from ruyso_app.ui.node_preview import figure_to_png_bytes, png_bytes_to_pixmap
from ruyso_app.ui.preview_card import PLATE_RADIUS, figure_aspect

_JOB = "figures"
_MARGIN = 14.0
#: Re-render this long after the last resize, not on every frame of a drag.
_RESIZE_DELAY_MS = 150
_FORMATS = {"png": "PNG image (*.png)", "svg": "SVG image (*.svg)", "pdf": "PDF document (*.pdf)"}


class _Plate(QWidget):
    """The figure on its white plate, centred and fitted to the space."""

    def __init__(self, panel: "FiguresPanel") -> None:
        super().__init__(panel)
        self._panel = panel
        self.pixmap: QPixmap | None = None

    def plate_rect(self) -> QRectF:
        bounds = QRectF(self.rect()).adjusted(_MARGIN, _MARGIN, -_MARGIN, -_MARGIN)
        if self.pixmap is not None and not self.pixmap.isNull():
            aspect = self.pixmap.height() / max(self.pixmap.width(), 1)
        else:
            aspect = figure_aspect(self._panel.figure())
        width = max(min(bounds.width(), bounds.height() / aspect), 1.0)
        height = width * aspect
        return QRectF(bounds.center().x() - width / 2, bounds.center().y() - height / 2, width, height)

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt override
        look = theme.current_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.setPen(QColor(look.border_color))
        painter.drawLine(0, 0, self.width(), 0)  # the same hairline as under the Documentation bar
        if self._panel.figure() is None:
            painter.setPen(QColor(theme.muted_text_color(look)))
            painter.drawText(self.rect(), Qt.AlignCenter, "Run the pipeline to see its figures here.")
            return
        plate = self.plate_rect()
        path = QPainterPath()
        path.addRoundedRect(plate, PLATE_RADIUS, PLATE_RADIUS)
        painter.fillPath(path, QColor("white"))
        if self.pixmap is not None:
            painter.setClipPath(path)
            painter.drawPixmap(plate, self.pixmap, QRectF(self.pixmap.rect()))
            painter.setClipping(False)
        painter.setPen(QColor(look.border_color))
        painter.drawPath(path)

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        self._panel._resize_timer.start()


class FiguresPanel(QWidget):
    """Every figure of the last run, stepped through with ``‹ ›``."""

    #: A node id whose figure should open in its own window.
    zoom_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ruysoFigures")
        self.setAttribute(Qt.WA_StyledBackground)  # the QSS page colour
        self.setFocusPolicy(Qt.StrongFocus)  # Left / Right step through
        #: Where Export starts; ``MainWindow`` points it at the export folder.
        self.export_folder: Callable[[], str] = lambda: ""
        self._items: list[tuple[str, str, Any]] = []  # (node id, name, figure)
        self._index = 0
        self._requested: tuple[Any, int] | None = None

        self._prev = pane_tool("‹", "Previous figure (Left)", self)
        self._next = pane_tool("›", "Next figure (Right)", self)
        for button in (self._prev, self._next):
            button.setObjectName("ruysoPaneArrow")
        self._prev.clicked.connect(lambda: self.step(-1))
        self._next.clicked.connect(lambda: self.step(1))
        self._count = QLabel(self)
        self._count.setObjectName("ruysoPaneMuted")
        self._title = QLabel(self)
        self._title.setObjectName("ruysoPaneTitle")
        self._zoom = pane_tool("Zoom ↗", "Open this figure in its own window", self)
        self._zoom.clicked.connect(self._on_zoom)
        self._export = pane_tool("Export...", "Save this figure as an image or a PDF", self)
        self._export.clicked.connect(self.export)

        bar = QWidget(self)
        bar.setObjectName("ruysoPaneBar")
        row = QHBoxLayout(bar)
        row.setContentsMargins(8, 4, 8, 4)
        row.setSpacing(4)
        row.addWidget(self._prev)
        row.addWidget(self._next)
        row.addSpacing(6)
        row.addWidget(self._count)
        row.addSpacing(8)
        row.addWidget(self._title, 1)
        row.addWidget(self._zoom)
        row.addWidget(self._export)

        self.plate = _Plate(self)
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(_RESIZE_DELAY_MS)
        self._resize_timer.timeout.connect(self._render)
        render_queue.queue().rendered.connect(self._on_rendered)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(bar)
        layout.addWidget(self.plate, 1)
        self._refresh()

    # -- content -----------------------------------------------------------

    def figure(self) -> Any:
        return self._items[self._index][2] if self._items else None

    def current_node(self) -> str | None:
        return self._items[self._index][0] if self._items else None

    def set_figures(self, items: list[tuple[str, str, Any]]) -> None:
        """A run's figures; the one on show stays on show if it still exists."""
        current = self.current_node()
        self._items = list(items)
        ids = [node_id for node_id, _, _ in self._items]
        if current in ids:
            self._index = ids.index(current)
        else:
            self._index = min(self._index, max(len(ids) - 1, 0))
            self.plate.pixmap = None  # a different plot: never show the old one
        self._refresh()

    def show_node(self, node_id: str) -> None:
        """Bring ``node_id``'s figure to the front, if it has one."""
        ids = [item[0] for item in self._items]
        if node_id in ids and ids.index(node_id) != self._index:
            self._index = ids.index(node_id)
            self.plate.pixmap = None
            self._refresh()

    def step(self, delta: int) -> None:
        index = min(max(self._index + delta, 0), max(len(self._items) - 1, 0))
        if index != self._index:
            self._index = index
            self.plate.pixmap = None
            self._refresh()

    def keyPressEvent(self, event) -> None:  # noqa: N802 - Qt override
        if event.key() in (Qt.Key_Left, Qt.Key_Right):
            self.step(-1 if event.key() == Qt.Key_Left else 1)
        else:
            super().keyPressEvent(event)

    def _refresh(self) -> None:
        count = len(self._items)
        self._prev.setEnabled(self._index > 0)
        self._next.setEnabled(self._index < count - 1)
        self._count.setText(f"{self._index + 1} of {count}" if count else "No figures")
        self._title.setText(self._items[self._index][1] if count else "")
        self._zoom.setEnabled(bool(count))
        self._export.setEnabled(bool(count))
        self._render()
        self.plate.update()

    # -- rendering -----------------------------------------------------------

    def _render(self) -> None:
        figure = self.figure()
        if figure is None or not self.plate.isVisible():
            return
        pixels = round(self.plate.plate_rect().width() * self.plate.devicePixelRatioF())
        if pixels < 8 or self._requested == (figure, pixels):
            return
        self._requested = (figure, pixels)
        render_queue.queue().submit(
            (_JOB, id(self)), figure, lambda fig: figure_to_png_bytes(fig, width_px=pixels)
        )

    def _on_rendered(self, key: Any, figure: Any, data: Any) -> None:
        if key != (_JOB, id(self)):
            return
        if figure is not self.figure():
            return  # stepped past it meanwhile
        if data is None:
            self._requested = None  # failed: let the next resize ask again
            return
        try:
            self.plate.pixmap = png_bytes_to_pixmap(data)
            self.plate.pixmap.setDevicePixelRatio(self.plate.devicePixelRatioF())
            self.plate.update()
        except RuntimeError:  # the pane was destroyed while it drew
            pass

    def showEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().showEvent(event)
        self._render()  # nothing was drawn while the tab was hidden

    def apply_theme(self) -> None:
        self.plate.update()

    # -- actions -------------------------------------------------------------

    def _on_zoom(self) -> None:
        if self.current_node() is not None:
            self.zoom_requested.emit(self.current_node())

    def export(self) -> None:
        """Save the figure on show, with the Export preferences."""
        figure = self.figure()
        if figure is None:
            return
        preferred = str(settings.get("export.figure_format"))
        filters = ";;".join(sorted(_FORMATS.values(), key=lambda f: f != _FORMATS.get(preferred)))
        name = self._items[self._index][1]
        start = f"{self.export_folder() or '.'}/{name}.{preferred}"
        path, chosen = QFileDialog.getSaveFileName(self, "Export Figure", start, filters)
        if not path:
            return
        if "." not in path.rsplit("/", 1)[-1]:  # the format follows the filter picked
            path += "." + next((k for k, f in _FORMATS.items() if f == chosen), "png")
        try:
            with figure_guard():
                figure.savefig(
                    path,
                    dpi=settings.get("export.figure_dpi"),
                    transparent=bool(settings.get("export.transparent")),
                    bbox_inches="tight" if settings.get("export.bbox_tight") else None,
                )
        except Exception as exc:  # noqa: BLE001 - reported, not swallowed
            QMessageBox.warning(self, "Could not export figure", str(exc))
