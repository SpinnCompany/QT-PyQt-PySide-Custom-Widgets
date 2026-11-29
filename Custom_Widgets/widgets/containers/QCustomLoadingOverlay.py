########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomLoadingOverlay - a blocking loading scrim with a spinner.
##
## Covers its parent widget with a translucent scrim and a centered spinner
## plus an optional message, so a slow section can show progress without the
## user clicking through it. Show it with showOverlay("Loading...") and clear
## it with hideOverlay(); it follows the parent's size while visible. Colours
## come from code via applyColors(...); the defaults mirror the primary /
## surface-muted semantic roles.
##
##   ov = QCustomLoadingOverlay(self)
##   ov.showOverlay("Fetching your widgets...")
##   ...
##   ov.hideOverlay()
########################################################################
from qtpy.QtCore import Qt, QVariantAnimation, Property, QRectF
from qtpy.QtGui import QColor, QPainter, QPen, QBrush
from qtpy.QtWidgets import QWidget, QLabel

# Default theme colours (mirror the primary / surface-muted semantic roles).
# ALL-CAPS module constants are the design linter's sanctioned home for colour
# literals; use applyColors() / the color properties to retheme at runtime.
DEFAULT_SPINNER = "#2563eb"
DEFAULT_TRACK = "#e2e8f0"
DEFAULT_TEXT = "#0f172a"


class QCustomLoadingOverlay(QWidget):

    WIDGET_ICON = "components/icons/spinner.png"
    WIDGET_TOOLTIP = "A blocking loading scrim with a spinner and message"
    WIDGET_MODULE = "Custom_Widgets.QCustomLoadingOverlay"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomLoadingOverlay' name='customLoadingOverlay'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>320</width><height>240</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomLoadingOverlay",
        "props": {"message": {"type": "string", "default": "Loading..."},
                  "spinnerSize": {"type": "int", "default": 44},
                  "scrimAlpha": {"type": "int", "default": 110}},
        "signals": [],
        # Intentionally no tokens_used: this widget resolves no token roles by
        # default (defaults mirror primary / surface-muted); use applyColors().
    }

    # Rich editors for the Designer "Custom Properties" dock (see
    # DesignerTools.CustomPropertiesDock).
    DESIGNER_CUSTOM_PROPS = [
        {"name": "message", "kind": "str", "group": "General"},
        {"name": "spinnerSize", "kind": "int", "group": "General"},
        {"name": "scrimAlpha", "kind": "int", "group": "General"},
        {"name": "spinnerColor", "kind": "color", "group": "Colors"},
        {"name": "trackColor", "kind": "color", "group": "Colors"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomLoadingOverlay")
        self._message = "Loading..."
        self._spinner_size = 44
        self._scrim_alpha = 110
        self._angle = 0.0

        # theme colours (defaults mirror primary / surface-muted)
        self._c_spinner = QColor(DEFAULT_SPINNER)
        self._c_track = QColor(DEFAULT_TRACK)
        self._c_text = QColor(DEFAULT_TEXT)

        self._label = QLabel(self._message, self)
        self._label.setObjectName("loadingMessage")
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setWordWrap(True)
        self._label.setStyleSheet(
            "background: transparent; color: %s; font-size: 13px; font-weight: 600;"
            % self._c_text.name())

        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(360.0)
        self._anim.setDuration(900)
        self._anim.setLoopCount(-1)
        self._anim.valueChanged.connect(self._onTick)

        self.hide()
        if parent is not None:
            parent.installEventFilter(self)

    # -- animation --
    def _onTick(self, v):
        self._angle = float(v)
        self.update()

    # -- public API --
    def showOverlay(self, message=None):
        if message is not None:
            self.setMessage(message)
        if self.parentWidget() is not None:
            self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self._center_label()
        if self._anim.state() != QVariantAnimation.Running:
            self._anim.start()

    def hideOverlay(self):
        self._anim.stop()
        self.hide()

    def setMessage(self, text):
        self._message = str(text)
        self._label.setText(self._message)
        self._label.setVisible(bool(self._message))
        self._label.setAccessibleDescription(self._message)
        self._center_label()

    def _center_label(self):
        if not self._label.isVisibleTo(self):
            return
        self._label.adjustSize()
        lw = min(self.width(), max(120, self._label.width()))
        self._label.setFixedWidth(lw)
        self._label.adjustSize()
        lh = self._label.height()
        cx = (self.width() - lw) // 2
        cy = self._spinner_center_y() + self._spinner_size // 2 + 14
        self._label.move(cx, cy)

    def _spinner_center_y(self):
        # leave room for the message below the spinner
        return max(self._spinner_size // 2 + 8, (self.height() - 28) // 2)

    # ------------------------------------------------------------------ #
    ## Backdrop paint + interaction
    # ------------------------------------------------------------------ #
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.fillRect(self.rect(), QBrush(QColor(0, 0, 0, self._scrim_alpha)))

        d = self._spinner_size
        cx = self.width() / 2.0
        cy = self._spinner_center_y()
        box = QRectF(cx - d / 2.0, cy - d / 2.0, d, d)
        pen_w = max(3.0, d * 0.14)

        track = QPen(self._c_track, pen_w)
        track.setCapStyle(Qt.RoundCap)
        p.setPen(track)
        p.drawEllipse(box)

        arc = QPen(self._c_spinner, pen_w)
        arc.setCapStyle(Qt.RoundCap)
        p.setPen(arc)
        # 270-degree sweep, angles in 1/16th degree, counter-clockwise from 3 o'clock
        p.drawArc(box, int(-self._angle * 16), int(-270 * 16))
        p.end()

    def resizeEvent(self, e):
        self._center_label()
        super().resizeEvent(e)

    def eventFilter(self, obj, ev):
        from qtpy.QtCore import QEvent
        if obj is self.parentWidget() and ev.type() == QEvent.Resize and self.isVisible():
            self.setGeometry(self.parentWidget().rect())
            self._center_label()
        return super().eventFilter(obj, ev)

    # ------------------------------------------------------------------ #
    ## Theming
    # ------------------------------------------------------------------ #
    def applyColors(self, spinner=None, track=None, text=None):
        if spinner is not None: self._c_spinner = QColor(spinner)
        if track is not None: self._c_track = QColor(track)
        if text is not None:
            self._c_text = QColor(text)
            self._label.setStyleSheet(
                "background: transparent; color: %s; font-size: 13px; font-weight: 600;"
                % self._c_text.name())
        self.update()

    # -- properties --
    @Property(str)
    def message(self):
        return self._message

    @message.setter
    def message(self, value):
        self.setMessage(value)

    @Property(int)
    def spinnerSize(self):
        return self._spinner_size

    @spinnerSize.setter
    def spinnerSize(self, value):
        self._spinner_size = int(value)
        self._center_label()
        self.update()

    @Property(int)
    def scrimAlpha(self):
        return self._scrim_alpha

    @scrimAlpha.setter
    def scrimAlpha(self, value):
        self._scrim_alpha = int(value)
        self.update()

    @Property(QColor)
    def spinnerColor(self):
        return QColor(self._c_spinner)

    @spinnerColor.setter
    def spinnerColor(self, value):
        self._c_spinner = QColor(value)
        self.update()

    @Property(QColor)
    def trackColor(self):
        return QColor(self._c_track)

    @trackColor.setter
    def trackColor(self, value):
        self._c_track = QColor(value)
        self.update()