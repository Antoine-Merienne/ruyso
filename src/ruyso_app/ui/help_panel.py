"""
The Documentation tab of the Pipeline tab's bottom strip: the user booklet
(``Documentation/``) for the selected node, or its contents page when
nothing is selected.

The pages are the Markdown files themselves. A build ships them inside the
package as ``ruyso_app/docs`` (``setup.py``, ``packaging/ruyso.spec``); a
source checkout reads them where they are. Qt draws Markdown but gives its
headings no anchors, so ``page.md#section`` is shown by cutting that section
out of the page. A link that leaves the booklet opens on GitHub.
"""

from __future__ import annotations

import html
import posixpath
import re
from pathlib import Path

from PySide6.QtCore import QByteArray, Qt, QUrl
from PySide6.QtGui import (
    QBrush,
    QColor,
    QDesktopServices,
    QFont,
    QImage,
    QTextBlockFormat,
    QTextCharFormat,
    QTextCursor,
    QTextDocument,
    QTextFrameFormat,
    QTextTable,
)
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QTextBrowser,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import ruyso_app
from ruyso_app.ui import theme

#: The repository on GitHub, where every page also lives.
ONLINE = "https://github.com/Antoine-Merienne/ruyso/blob/main/"
ISSUES = "https://github.com/Antoine-Merienne/ruyso/issues"

_PACKAGE = Path(ruyso_app.__file__).resolve().parent
_HEADING = re.compile(r"(#{1,6}) (.+)")


def docs_root() -> Path | None:
    """The booklet's folder: shipped in the package, else the source tree's."""
    for root in (_PACKAGE / "docs", _PACKAGE.parents[1] / "Documentation"):
        if (root / "README.md").is_file():
            return root
    return None


def online_url(root: Path, page: Path, anchor: str = "") -> str:
    """Where ``page`` (which may lie outside the booklet) is on GitHub."""
    relative = posixpath.relpath(page.as_posix(), root.as_posix())
    url = ONLINE + posixpath.normpath(posixpath.join("Documentation", relative))
    return f"{url}#{anchor}" if anchor else url


def slug(heading: str) -> str:
    """GitHub's anchor for a heading (as ``Documentation/build.py`` makes them)."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def section(text: str, anchor: str) -> str | None:
    """The heading whose anchor is ``anchor``, down to the next one as high."""
    lines = text.splitlines()
    fenced, start, level = False, None, 0
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
        match = None if fenced else _HEADING.fullmatch(line)
        if match is None:
            continue
        if start is None:
            if slug(match[2]) == anchor:
                start, level = i, len(match[1])
        elif len(match[1]) <= level:
            return "\n".join(lines[start:i])
    return "\n".join(lines[start:]) if start is not None else None


def for_qt(text: str) -> str:
    """Qt's Markdown drops ``<details>``: keep what it folds, unfolded."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"</?details>", "", text)
    text = re.sub(r"^(#+) `([^`]+)`$", r"\1 \2", text, flags=re.M)  # a node's name, full size
    return re.sub(r"<summary>(.*?)</summary>", r"**\1**", text)


def _tint(base: str, over: str, amount: float) -> QColor:
    """``base`` moved ``amount`` of the way towards ``over`` (both hex)."""
    a, b = QColor(base), QColor(over)
    return QColor(
        round(a.red() + (b.red() - a.red()) * amount),
        round(a.green() + (b.green() - a.green()) * amount),
        round(a.blue() + (b.blue() - a.blue()) * amount),
    )


#: Heading level -> (size relative to the body text, space above, space below).
_HEADINGS = {1: (1.55, 4, 10), 2: (1.25, 18, 6), 3: (1.1, 16, 4)}


def _has_image(block) -> bool:
    it = block.begin()
    while not it.atEnd():
        if it.fragment().charFormat().isImageFormat():
            return True
        it += 1
    return False


def polish(doc: QTextDocument, base: QFont, look: theme.Theme) -> None:
    """Restyle what Qt's Markdown import produced to match the app.

    Qt draws Markdown with its own defaults -- serif code, boxed tables with
    gaps between the cells, browser-blue links -- and a stylesheet does not
    reach it, so the formats are set on the document itself, from the theme.
    """
    size = base.pointSizeF() if base.pointSizeF() > 0 else 13.0
    mono = QFont(theme.MONOSPACE_FONT_FAMILY.split(",")[1].strip(" '"))
    mono.setPointSizeF(size * 0.92)
    code_fill = QBrush(_tint(look.panel_background, look.text_color, 0.08))
    muted = QColor(theme.muted_text_color(look))

    cursor = QTextCursor(doc)
    cursor.beginEditBlock()
    block = doc.begin()
    while block.isValid():
        fmt = block.blockFormat()
        level = fmt.headingLevel()
        cursor.setPosition(block.position())
        if level:
            scale, above, below = _HEADINGS.get(level, (1.0, 12, 4))
            fmt.setTopMargin(above if block != doc.begin() else 0)
            fmt.setBottomMargin(below)
            cursor.setBlockFormat(fmt)
            cursor.movePosition(QTextCursor.EndOfBlock, QTextCursor.KeepAnchor)
            heading = QTextCharFormat()
            heading.setFontPointSize(size * scale)
            heading.setFontWeight(QFont.DemiBold if level > 1 else QFont.Bold)
            cursor.mergeCharFormat(heading)
        elif fmt.nonBreakableLines():  # a fenced code block
            fmt.setBackground(code_fill)
            fmt.setLeftMargin(4)
            first = not block.previous().blockFormat().nonBreakableLines()
            last = not block.next().blockFormat().nonBreakableLines()
            fmt.setTopMargin(4 if first else 0)
            fmt.setBottomMargin(10 if last else 0)
            cursor.setBlockFormat(fmt)
        else:
            if not _has_image(block):  # a proportional height stretches a picture's line too
                fmt.setLineHeight(135, QTextBlockFormat.ProportionalHeight.value)
            fmt.setBottomMargin(6)
            cursor.setBlockFormat(fmt)
        it = block.begin()
        while not it.atEnd():
            fragment = it.fragment()
            char = fragment.charFormat()
            change = QTextCharFormat()
            if char.isAnchor():
                change.setForeground(QColor(look.highlight_color))
                change.setFontUnderline(False)
            if char.fontFixedPitch() or block.blockFormat().nonBreakableLines():
                change.setFont(mono, QTextCharFormat.FontPropertiesSpecifiedOnly)
                change.setFontFamilies([mono.family()])
                change.setFontPointSize(mono.pointSizeF())
                if not block.blockFormat().nonBreakableLines():
                    change.setBackground(code_fill)
            if change.properties():
                cursor.setPosition(fragment.position())
                cursor.setPosition(fragment.position() + fragment.length(), QTextCursor.KeepAnchor)
                cursor.mergeCharFormat(change)
            it += 1
        block = block.next()

    # Tables: hairlines in the theme's border colour, no gaps, a tinted header.
    header_fill = QBrush(_tint(look.panel_background, look.text_color, 0.05))
    frames = [doc.rootFrame()]
    while frames:
        frame = frames.pop()
        frames.extend(frame.childFrames())
        if not isinstance(frame, QTextTable):
            continue
        table = frame
        tf = table.format()
        tf.setBorder(1)
        tf.setBorderBrush(QBrush(QColor(look.border_color)))
        tf.setBorderStyle(QTextFrameFormat.BorderStyle_Solid)
        tf.setBorderCollapse(True)
        tf.setCellSpacing(0)
        tf.setCellPadding(6)
        tf.setTopMargin(4)
        tf.setBottomMargin(10)
        table.setFormat(tf)
        for column in range(table.columns()):
            cell = table.cellAt(0, column)
            cf = cell.format()
            cf.setBackground(header_fill)
            cf.setFontWeight(QFont.DemiBold)
            cf.setForeground(muted)
            cell.setFormat(cf)
    cursor.endEditBlock()

    root = doc.rootFrame().frameFormat()
    root.setMargin(0)
    root.setLeftMargin(16)
    root.setRightMargin(16)
    root.setTopMargin(12)
    root.setBottomMargin(16)
    doc.rootFrame().setFrameFormat(root)


class _Browser(QTextBrowser):
    """A reading column: pictures fit it, and lines stop at a readable width."""

    MAX_IMAGE = 440
    MAX_TEXT = 760  # past this, a line is too long to read comfortably

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        self.document().setTextWidth(min(self.MAX_TEXT, self.viewport().width()))

    def loadResource(self, kind: int, url: QUrl):  # noqa: N802 - Qt override
        image = super().loadResource(kind, url)
        if kind == QTextDocument.ImageResource and isinstance(image, (bytes, QByteArray)):
            image = QImage.fromData(image)  # what a file comes back as
        if kind == QTextDocument.ImageResource and isinstance(image, QImage):
            width = min(self.MAX_IMAGE, max(self.viewport().width() - 48, 200))
            ratio = self.devicePixelRatioF()  # sharp on a high-density screen
            if image.width() > width * ratio:
                image = image.scaledToWidth(round(width * ratio), Qt.SmoothTransformation)
                image.setDevicePixelRatio(ratio)
        return image


def pane_tool(text: str, tip: str, parent: QWidget) -> QToolButton:
    button = QToolButton(parent)
    button.setObjectName("ruysoPaneTool")
    button.setText(text)
    button.setToolTip(tip)
    button.setCursor(Qt.PointingHandCursor)
    return button


class HelpPanel(QWidget):
    """The booklet, browsed in place: Back, a breadcrumb, and Open Online."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("ruysoHelpPanel")
        self.root = docs_root()
        self.view = _Browser(self)
        self.view.setObjectName("ruysoHelp")
        self.view.setOpenLinks(False)  # every link goes through _follow
        self.view.anchorClicked.connect(self._follow)

        self._history: list[tuple[Path, str]] = []
        self._where: tuple[Path, str] | None = None
        self._node_type: str | None = ""  # "" = never set, so None shows Contents

        self._back = pane_tool("‹", "Back", self)
        self._back.setObjectName("ruysoPaneArrow")
        self._back.clicked.connect(self.back)
        self._crumbs = QLabel(self)
        self._crumbs.setObjectName("ruysoHelpCrumbs")
        self._crumbs.setTextFormat(Qt.RichText)
        self._crumbs.linkActivated.connect(self._on_crumb)
        online = pane_tool("Open online ↗", "Show this page in your web browser", self)
        online.clicked.connect(self.open_online)

        bar = QWidget(self)
        bar.setObjectName("ruysoPaneBar")
        row = QHBoxLayout(bar)
        row.setContentsMargins(8, 4, 8, 4)
        row.setSpacing(6)
        row.addWidget(self._back)
        row.addWidget(self._crumbs, 1)
        row.addWidget(online)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(bar)
        layout.addWidget(self.view)
        self.home()

    # -- what to show ------------------------------------------------------

    def show_node(self, node_type: str | None, category: str = "") -> None:
        """The selected node's section; Contents once nothing is selected.

        Only a change of selection moves the page, so the reader is not
        sent back to Contents every time the pipeline runs."""
        if node_type == self._node_type:
            return
        self._node_type = node_type
        if node_type is None or self.root is None:
            self.home()
        else:
            self.open(self.root / "nodes" / f"{category}.md", node_type)

    def home(self) -> None:
        if self.root is None:
            self.view.setMarkdown(
                "The documentation is not installed with this copy of Ruyso.\n\n"
                f"[Read it online]({ONLINE}Documentation/README.md)"
            )
            self._back.setEnabled(False)
            return
        self.open(self.root / "README.md")

    def open(self, page: Path, anchor: str = "") -> None:
        if self._where is not None and self._where != (page, anchor):
            self._history.append(self._where)
        self._show(page, anchor)

    def back(self) -> None:
        if self._history:
            self._show(*self._history.pop())

    def open_online(self) -> None:
        if self.root is not None and self._where is not None:
            QDesktopServices.openUrl(QUrl(online_url(self.root, *self._where)))

    def apply_theme(self) -> None:
        """Redraw the page in the new theme's colours."""
        if self._where is not None:
            self._show(*self._where)

    def _show(self, page: Path, anchor: str) -> None:
        self._where = (page, anchor)
        text = page.read_text(encoding="utf-8")
        part = section(text, anchor) if anchor else None
        # Pictures and links in the page are relative to it.
        doc = self.view.document()
        doc.setBaseUrl(QUrl.fromLocalFile(str(page)))
        self.view.setMarkdown(for_qt(part or text))
        polish(doc, self.view.font(), theme.current_theme())
        self.view.verticalScrollBar().setValue(0)
        self._back.setEnabled(bool(self._history))
        self._crumbs.setText(self._trail(page, text, part))

    def _trail(self, page: Path, text: str, part: str | None) -> str:
        """Contents › page › section, every step but the last a link."""
        look = theme.current_theme()
        steps = [("home", "Contents")]
        if page != self.root / "README.md":
            title = next((line[2:] for line in text.splitlines() if line.startswith("# ")), page.stem)
            steps.append(("page", title))
        if part:
            steps.append(("", part.splitlines()[0].lstrip("# ").strip("`")))
        muted = theme.muted_text_color(look)
        shown = [
            f'<a href="{key}" style="color:{muted}; text-decoration:none">{html.escape(label)}</a>'
            for key, label in steps[:-1]
        ]
        shown.append(f'<span style="color:{look.text_color}; font-weight:600">{html.escape(steps[-1][1])}</span>')
        return f' <span style="color:{muted}">›</span> '.join(shown)

    def _on_crumb(self, key: str) -> None:
        if key == "home":
            self.home()
        elif self._where is not None:
            self.open(self._where[0])

    def _follow(self, url: QUrl) -> None:
        if url.scheme() in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)
            return
        if self._where is None or self.root is None:
            return
        anchor = url.fragment()
        page = self._where[0]
        if url.isLocalFile():
            page = Path(url.toLocalFile())
        elif url.path():
            page = Path(posixpath.normpath((page.parent / url.path()).as_posix()))
        if page.suffix == ".md" and page.is_file() and page.is_relative_to(self.root):
            self.open(page, anchor)
        else:  # a data file, the README, INSTALL.md...
            QDesktopServices.openUrl(QUrl(online_url(self.root, page, anchor)))
