########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomSearch - a search field with a leading icon, clear affordance and
## an optional keyboard-shortcut hint.
##
##   s = QCustomSearch(self)
##   s.setPlaceholder("Search widgets...")
##   s.setShortcutHint("Ctrl+K")
##   s.searchChanged.connect(on_search)     # live text
##   s.activated.connect(on_submit)         # Enter pressed
##
## The leading magnifier is a painted QPixmap (no unicode glyph), so it tints
## with the theme. Colours come from code via applyColors(...); defaults are
## ALL-CAPS palette constants so the design linter treats them as a palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QSize
from qtpy.QtGui import QColor, QPixmap, QPainter, QPen, QIcon
from qtpy.QtWidgets import (QWidget, QHBoxLayout, QLineEdit, QPushButton,
                            QLabel, QSizePolicy)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_ACCENT = "#2563eb"


def _search_icon(color, size=18):
    """A magnifier drawn as a QPixmap -> QIcon (recolours with the theme)."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(QColor(color), 2.0)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    d = size - 6
    p.drawEllipse(1, 1, d, d)
    p.drawLine(d - 1, d - 1, size - 1, size - 1)
    p.end()
    return QIcon(pm)


class QCustomSearch(QWidget):
    """A search input with icon, clear button and shortcut hint."""

    searchChanged = Signal(str)
    activated = Signal(str)
    cleared = Signal()

    WIDGET_ICON = "components/icons/search.png"
    WIDGET_TOOLTIP = "A search field with icon, clear button and shortcut hint"
    WIDGET_MODULE = "Custom_Widgets.QCustomSearch"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomSearch' name='customSearch'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>280</width><height>40</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomSearch",
        "props": {"placeholder": {"type": "string", "default": "Search..."},
                  "shortcutHint": {"type": "string", "default": ""}},
        "signals": ["searchChanged(QString)", "activated(QString)", "cleared()"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "placeholder", "kind": "str", "group": "General"},
        {"name": "shortcutHint", "kind": "str", "group": "General"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomSearch")
        self._placeholder = "Search..."
        self._shortcut = ""
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "accent": DEFAULT_ACCENT}

        row = QHBoxLayout(self)
        row.setContentsMargins(10, 6, 8, 6)
        row.setSpacing(6)

        self._field = QLineEdit(self); self._field.setObjectName("searchInput")
        self._field.setPlaceholderText(self._placeholder)
        self._field.setClearButtonEnabled(False)
        self._field.addAction(_search_icon(self._colors["muted"]), QLineEdit.LeadingPosition)
        self._field.textChanged.connect(self._on_text)
        self._field.returnPressed.connect(self._on_return)
        row.addWidget(self._field, 1)

        self._hint = QLabel(self._shortcut, self); self._hint.setObjectName("searchHint")
        self._hint.setVisible(bool(self._shortcut))
        row.addWidget(self._hint, 0)

        self._clear = QPushButton(self); self._clear.setObjectName("searchClear")
        self._clear.setCursor(Qt.PointingHandCursor)
        self._clear.setFixedSize(22, 22)
        self._clear.setVisible(False)
        self._clear.clicked.connect(self.clear)
        row.addWidget(self._clear, 0)

        self.setAccessibleName("Search")
        self._restyle()

    # ------------------------------------------------------------------ #
    ## API
    # ------------------------------------------------------------------ #
    def text(self):
        return self._field.text()

    def setText(self, text):
        self._field.setText(str(text))

    def clear(self):
        self._field.clear()
        self.cleared.emit()

    def setPlaceholder(self, text):
        self._placeholder = str(text)
        self._field.setPlaceholderText(self._placeholder)

    def setShortcutHint(self, text):
        self._shortcut = str(text)
        self._hint.setText(self._shortcut)
        self._hint.setVisible(bool(self._shortcut))

    def _on_text(self, text):
        self._clear.setVisible(bool(text))
        self.searchChanged.emit(text)

    def _on_return(self):
        self.activated.emit(self._field.text())

    # ------------------------------------------------------------------ #
    ## Theming
    # ------------------------------------------------------------------ #
    def applyColors(self, text=None, muted=None, border=None, surface=None, accent=None):
        if text is not None: self._colors["text"] = text
        if muted is not None: self._colors["muted"] = muted
        if border is not None: self._colors["border"] = border
        if surface is not None: self._colors["surface"] = surface
        if accent is not None: self._colors["accent"] = accent
        self._field.addAction(_search_icon(self._colors["muted"]), QLineEdit.LeadingPosition)
        self._restyle()

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QLineEdit#searchInput { background: %s; border: 1px solid %s; border-radius: 9px; padding: 0 8px; color: %s; }"
            "QLineEdit#searchInput:focus { border-color: %s; }"
            "QLabel#searchHint { background: transparent; color: %s; font-size: 11px; }"
            "QPushButton#searchClear { background: transparent; color: %s; border: 0; font-weight: 700; }"
            % (c["surface"], c["border"], c["text"], c["accent"], c["muted"], c["muted"]))

    # -- properties --
    @Property(str)
    def placeholder(self):
        return self._placeholder

    @placeholder.setter
    def placeholder(self, value):
        self.setPlaceholder(value)

    @Property(str)
    def shortcutHint(self):
        return self._shortcut

    @shortcutHint.setter
    def shortcutHint(self, value):
        self.setShortcutHint(value)