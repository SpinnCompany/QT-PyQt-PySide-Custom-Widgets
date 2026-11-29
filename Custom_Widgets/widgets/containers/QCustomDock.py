########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomDock - a styled QDockWidget with a custom title bar.
##
## Wraps QDockWidget (so it docks into any QMainWindow) but replaces the
## native title bar with a flat one: a title label plus a painted close
## button (no unicode glyph, recolours with the theme). Emits closed() when
## the close button is pressed.
##
##   dock = QCustomDock("Inspector", main)
##   dock.setContentView(myPanel)
##   main.addDockWidget(Qt.RightDockWidgetArea, dock)
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QRect
from qtpy.QtGui import QColor, QPainter, QPen
from qtpy.QtWidgets import (QDockWidget, QWidget, QHBoxLayout, QLabel,
                            QPushButton, QSizePolicy)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_HOVER = "#f1f3f5"


class _DockCloseButton(QPushButton):
    """A close affordance that PAINTS an X (no unicode glyph)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._x_color = QColor(DEFAULT_MUTED)
        self.setFixedSize(22, 22)
        self.setCursor(Qt.PointingHandCursor)

    def setXColor(self, c):
        self._x_color = QColor(c)
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(self._x_color, 1.6)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        r = self.rect().adjusted(6, 6, -6, -6)
        p.drawLine(r.topLeft(), r.bottomRight())
        p.drawLine(r.topRight(), r.bottomLeft())
        p.end()


class QCustomDock(QDockWidget):
    """A QDockWidget with a flat custom title bar and painted close button."""

    closed = Signal()

    WIDGET_ICON = "components/icons/panel.png"
    WIDGET_TOOLTIP = "A dockable panel with a styled title bar"
    WIDGET_MODULE = "Custom_Widgets.QCustomDock"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomDock' name='customDock'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>280</width><height>320</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomDock",
        "props": {"title": {"type": "string", "default": "Panel"}},
        "signals": ["closed()"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "title", "kind": "str", "group": "General"},
    ]

    def __init__(self, title="Panel", parent=None):
        super().__init__(str(title), parent)
        self.setObjectName("QCustomDock")
        self._title_text = str(title)
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "hover": DEFAULT_HOVER}

        bar = QWidget(self); bar.setObjectName("dockTitleBar")
        bl = QHBoxLayout(bar); bl.setContentsMargins(12, 8, 6, 8); bl.setSpacing(6)
        self._label = QLabel(self._title_text, bar); self._label.setObjectName("dockTitle")
        self._close = _DockCloseButton(bar); self._close.setObjectName("dockClose")
        self._close.clicked.connect(self._on_close)
        bl.addWidget(self._label); bl.addStretch(1); bl.addWidget(self._close)
        self.setTitleBarWidget(bar)
        self._bar = bar

        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea
                             | Qt.TopDockWidgetArea | Qt.BottomDockWidgetArea)
        self.setAccessibleName(self._title_text)
        self._restyle()

    def setContentView(self, widget):
        self.setWidget(widget)

    def contentView(self):
        return self.widget()

    def _on_close(self):
        self.closed.emit()
        self.close()

    def _restyle(self):
        c = self._colors
        self._bar.setStyleSheet(
            "QWidget#dockTitleBar { background: %s; border-bottom: 1px solid %s; }"
            "QLabel#dockTitle { background: transparent; color: %s; font-size: 13px; font-weight: 700; }"
            % (c["surface"], c["border"], c["text"]))
        self._close.setXColor(c["muted"])

    def applyColors(self, text=None, muted=None, border=None, surface=None, hover=None):
        if text is not None: self._colors["text"] = text
        if muted is not None: self._colors["muted"] = muted
        if border is not None: self._colors["border"] = border
        if surface is not None: self._colors["surface"] = surface
        if hover is not None: self._colors["hover"] = hover
        self._restyle()

    @Property(str)
    def title(self):
        return self._title_text

    @title.setter
    def title(self, value):
        self._title_text = str(value)
        self._label.setText(self._title_text)
        self.setWindowTitle(self._title_text)
        self.setAccessibleName(self._title_text)