########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomPdfViewer - a page viewer for PDF documents.
##
## Renders pages with QtPdf (PySide6.QtPdf / PyQt6.QtPdf) when the binding is
## installed. When QtPdf is unavailable the widget degrades gracefully to a
## message instead of raising, so it is always safe to place on a form.
##
##   v = QCustomPdfViewer(self)
##   v.load("/path/to/file.pdf")     # pageCount() -> N (0 if no QtPdf)
##   v.nextPage(); v.prevPage()
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QSize
from qtpy.QtGui import QColor, QPainter, QImage
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QScrollArea, QSizePolicy)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_ACCENT = "#2563eb"


def _load_qtpdf():
    """Return (QPdfDocument, QPdfPageRenderer) or (None, reason)."""
    try:
        from qtpy.QtPdf import QPdfDocument  # type: ignore
        try:
            from qtpy.QtPdf import QPdfPageRenderer  # type: ignore
            return QPdfDocument, QPdfPageRenderer
        except Exception:
            return QPdfDocument, None
    except Exception as exc:  # QtPdf not available in this binding
        return None, str(exc)


class QCustomPdfViewer(QWidget):
    """A PDF page viewer that degrades gracefully without QtPdf."""

    pageChanged = Signal(int)
    loaded = Signal(int)

    WIDGET_ICON = "components/icons/file.png"
    WIDGET_TOOLTIP = "A PDF page viewer (requires QtPdf)"
    WIDGET_MODULE = "Custom_Widgets.QCustomPdfViewer"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomPdfViewer' name='customPdfViewer'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>360</width><height>420</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomPdfViewer",
        "props": {"filePath": {"type": "string", "default": ""}},
        "signals": ["pageChanged(int)", "loaded(int)"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "filePath", "kind": "str", "group": "General"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomPdfViewer")
        self._file = ""
        self._page = 0
        self._count = 0
        self._doc = None
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "accent": DEFAULT_ACCENT}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(6)

        bar = QHBoxLayout(); bar.setContentsMargins(8, 6, 8, 6); bar.setSpacing(6)
        self._prev = QPushButton("Prev", self); self._prev.setObjectName("pdfNav")
        self._prev.setCursor(Qt.PointingHandCursor); self._prev.clicked.connect(self.prevPage)
        self._next = QPushButton("Next", self); self._next.setObjectName("pdfNav")
        self._next.setCursor(Qt.PointingHandCursor); self._next.clicked.connect(self.nextPage)
        self._counter = QLabel("0 / 0", self); self._counter.setObjectName("pdfCounter")
        self._counter.setAlignment(Qt.AlignCenter)
        bar.addWidget(self._prev); bar.addWidget(self._counter, 1); bar.addWidget(self._next)
        outer.addLayout(bar)

        self._scroll = QScrollArea(self); self._scroll.setObjectName("pdfScroll")
        self._scroll.setWidgetResizable(True)
        self._canvas = QLabel(self); self._canvas.setObjectName("pdfCanvas")
        self._canvas.setAlignment(Qt.AlignCenter)
        self._canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Ignored)
        self._scroll.setWidget(self._canvas)
        outer.addWidget(self._scroll, 1)

        self.setAccessibleName("PDF viewer")
        self._set_message("No document loaded")
        self._restyle()
        self._update_nav()

    # ------------------------------------------------------------------ #
    ## API
    # ------------------------------------------------------------------ #
    def load(self, path):
        self._file = str(path)
        QPdfDocument, _ = _load_qtpdf()
        if QPdfDocument is None:
            self._doc = None
            self._count = 0
            self._page = 0
            self._set_message("PDF rendering requires QtPdf (PySide6.QtPdf).")
            self._update_nav()
            return self._count
        doc = QPdfDocument(self)
        err = doc.load(self._file)
        if err is not None:
            self._doc = None
            self._count = 0
            self._set_message("Could not open document")
            self._update_nav()
            return 0
        self._doc = doc
        self._count = doc.pageCount()
        self._page = 0
        self._render()
        self._update_nav()
        self.loaded.emit(self._count)
        return self._count

    def pageCount(self):
        return self._count

    def currentPage(self):
        return self._page

    def nextPage(self):
        if self._page < self._count - 1:
            self._page += 1
            self._render()
            self._update_nav()
            self.pageChanged.emit(self._page)

    def prevPage(self):
        if self._page > 0:
            self._page -= 1
            self._render()
            self._update_nav()
            self.pageChanged.emit(self._page)

    # ------------------------------------------------------------------ #
    ## Internals
    # ------------------------------------------------------------------ #
    def _set_message(self, text):
        self._canvas.setText(text)
        self._canvas.setStyleSheet(
            "background: %s; color: %s; font-size: 13px; padding: 24px;"
            % (self._colors["surface"], self._colors["muted"]))

    def _render(self):
        if self._doc is None:
            return
        try:
            size = self._doc.pageSize(self._page)
            img = QImage(size, QImage.Format_ARGB32)
            img.fill(Qt.white)
            painter = QPainter(img)
            self._doc.render(self._page, painter)
            painter.end()
            from qtpy.QtGui import QPixmap
            self._canvas.setPixmap(QPixmap.fromImage(img))
        except Exception:
            self._set_message("Could not render page")

    def _update_nav(self):
        self._counter.setText("%d / %d" % (self._page + 1 if self._count else 0, self._count))
        self._prev.setEnabled(self._page > 0)
        self._next.setEnabled(self._page < self._count - 1)

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QPushButton#pdfNav { background: transparent; color: %s; border: 0; padding: 4px 10px; font-weight: 600; }"
            "QPushButton#pdfNav:hover { color: %s; }"
            "QPushButton#pdfNav:disabled { color: %s; }"
            "QLabel#pdfCounter { background: transparent; color: %s; font-size: 12px; }"
            "QScrollArea#pdfScroll { background: %s; border: 1px solid %s; border-radius: 8px; }"
            % (c["muted"], c["accent"], c["border"], c["text"], c["surface"], c["border"]))

    def applyColors(self, text=None, muted=None, border=None, surface=None, accent=None):
        if text is not None: self._colors["text"] = text
        if muted is not None: self._colors["muted"] = muted
        if border is not None: self._colors["border"] = border
        if surface is not None: self._colors["surface"] = surface
        if accent is not None: self._colors["accent"] = accent
        self._restyle()

    @Property(str)
    def filePath(self):
        return self._file

    @filePath.setter
    def filePath(self, value):
        if value:
            self.load(value)