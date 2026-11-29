########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomOnboarding - a step-by-step coach-mark tour.
##
## Overlays its parent with a dim scrim that CUTS OUT a highlight around the
## current target widget, and shows a bubble card (title, text, step counter,
## Prev / Next / Skip). Walk the user through a screen one control at a time.
##
##   tour = QCustomOnboarding(self)
##   tour.addStep(self.saveBtn, "Save", "Persist your changes")
##   tour.addStep(self.menuBtn, "Menu", "Open the navigation")
##   tour.finished.connect(...)
##   tour.start()
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QRect, QRectF, QEvent
from qtpy.QtGui import QColor, QPainter, QBrush, QPen, QPainterPath
from qtpy.QtWidgets import (QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QSizePolicy)

# Palette (ALL-CAPS = sanctioned constants for the design linter).
DEFAULT_ACCENT = "#2563eb"
DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_SCRIM = "#0f172a"
ON_ACCENT = "#ffffff"

_MARGIN = 16
_GAP = 12
_PAD = 6


class QCustomOnboarding(QWidget):
    """A coach-mark tour that highlights targets over a dim scrim."""

    stepChanged = Signal(int)
    finished = Signal()
    skipped = Signal()

    WIDGET_ICON = "components/icons/tutorial.png"
    WIDGET_TOOLTIP = "A step-by-step coach-mark tour with target highlights"
    WIDGET_MODULE = "Custom_Widgets.QCustomOnboarding"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomOnboarding' name='customOnboarding'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>420</width><height>320</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomOnboarding",
        "props": {"scrimAlpha": {"type": "int", "default": 140}},
        "signals": ["stepChanged(int)", "finished()", "skipped()"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "scrimAlpha", "kind": "int", "group": "General"},
        {"name": "accent", "kind": "color", "group": "Colors"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomOnboarding")
        self._steps = []          # list of (target, title, text)
        self._index = -1
        self._scrim_alpha = 140

        self._c_accent = QColor(DEFAULT_ACCENT)
        self._c_text = QColor(DEFAULT_TEXT)
        self._c_muted = QColor(DEFAULT_MUTED)
        self._c_border = QColor(DEFAULT_BORDER)
        self._c_surface = QColor(DEFAULT_SURFACE)
        self._c_scrim = QColor(DEFAULT_SCRIM)

        # bubble card
        self._bubble = QFrame(self)
        self._bubble.setObjectName("onboardingBubble")
        self._bubble.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        bl = QVBoxLayout(self._bubble)
        bl.setContentsMargins(18, 16, 18, 16)
        bl.setSpacing(6)
        self._title = QLabel("", self._bubble); self._title.setObjectName("onboardingTitle")
        self._title.setWordWrap(True)
        self._text = QLabel("", self._bubble); self._text.setObjectName("onboardingText")
        self._text.setWordWrap(True)
        bl.addWidget(self._title); bl.addWidget(self._text)

        controls = QHBoxLayout(); controls.setSpacing(8)
        self._counter = QLabel("", self._bubble); self._counter.setObjectName("onboardingCounter")
        self._prev = QPushButton("Prev", self._bubble); self._prev.setObjectName("onboardingGhost")
        self._prev.setCursor(Qt.PointingHandCursor); self._prev.clicked.connect(self.prev)
        self._skip = QPushButton("Skip", self._bubble); self._skip.setObjectName("onboardingGhost")
        self._skip.setCursor(Qt.PointingHandCursor); self._skip.clicked.connect(self.skip)
        self._next = QPushButton("Next", self._bubble); self._next.setObjectName("onboardingPrimary")
        self._next.setCursor(Qt.PointingHandCursor); self._next.clicked.connect(self.next)
        controls.addWidget(self._counter); controls.addStretch(1)
        controls.addWidget(self._prev); controls.addWidget(self._skip); controls.addWidget(self._next)
        bl.addLayout(controls)

        self.hide()
        self._restyle()
        if parent is not None:
            parent.installEventFilter(self)

    # ------------------------------------------------------------------ #
    ## Steps API
    # ------------------------------------------------------------------ #
    def addStep(self, target, title, text=""):
        self._steps.append((target, str(title), str(text)))
        return len(self._steps) - 1

    def clearSteps(self):
        self._steps = []

    def currentStep(self):
        return self._index

    def start(self):
        if not self._steps:
            return
        self._index = 0
        if self.parentWidget() is not None:
            self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self._show_step()

    def next(self):
        if self._index < 0:
            return
        if self._index >= len(self._steps) - 1:
            self.finish()
            return
        self._index += 1
        self._show_step()

    def prev(self):
        if self._index > 0:
            self._index -= 1
            self._show_step()

    def skip(self):
        self.hide()
        self.skipped.emit()

    def finish(self):
        self.hide()
        self.finished.emit()

    # ------------------------------------------------------------------ #
    ## Internals
    # ------------------------------------------------------------------ #
    def _current_target_rect(self):
        if not (0 <= self._index < len(self._steps)):
            return None
        target = self._steps[self._index][0]
        if target is None:
            return None
        # Translate the target's geometry up the parent chain into the overlay's
        # coordinates. Avoids QWidget.mapTo(), which can crash on some bindings.
        r = QRect(target.geometry())
        w = target.parentWidget()
        while w is not None and w is not self:
            r.translate(w.geometry().topLeft())
            w = w.parentWidget()
        return QRectF(r).adjusted(-_PAD, -_PAD, _PAD, _PAD)

    def _show_step(self):
        _, title, text = self._steps[self._index]
        self._title.setText(title)
        self._text.setText(text)
        self._text.setVisible(bool(text))
        self._counter.setText("%d / %d" % (self._index + 1, len(self._steps)))
        self._prev.setVisible(self._index > 0)
        self._next.setText("Finish" if self._index >= len(self._steps) - 1 else "Next")
        self._bubble.adjustSize()
        self._position_bubble()
        self.update()
        self.stepChanged.emit(self._index)

    def _position_bubble(self):
        hl = self._current_target_rect()
        bw, bh = self._bubble.width(), self._bubble.height()
        if hl is None:
            x = (self.width() - bw) // 2
            y = (self.height() - bh) // 2
        else:
            x = int(hl.left())
            below = int(hl.bottom()) + _GAP
            if below + bh <= self.height() - _MARGIN:
                y = below
            else:
                y = int(hl.top()) - _GAP - bh
            x = max(_MARGIN, min(x, self.width() - bw - _MARGIN))
            y = max(_MARGIN, y)
        self._bubble.move(x, y)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        path = QPainterPath()
        path.addRect(QRectF(self.rect()))
        hl = self._current_target_rect()
        if hl is not None:
            path.addRoundedRect(hl, 8, 8)
            path.setFillRule(Qt.OddEvenFill)
        p.fillPath(path, QBrush(QColor(self._c_scrim.red(), self._c_scrim.green(),
                                       self._c_scrim.blue(), self._scrim_alpha)))
        if hl is not None:
            pen = QPen(self._c_accent, 2.0)
            p.setPen(pen)
            p.drawRoundedRect(hl, 8, 8)
        p.end()

    def resizeEvent(self, e):
        if self.isVisible():
            self._position_bubble()
        super().resizeEvent(e)

    def eventFilter(self, obj, ev):
        if obj is self.parentWidget() and ev.type() == QEvent.Resize and self.isVisible():
            self.setGeometry(self.parentWidget().rect())
            self._position_bubble()
        return super().eventFilter(obj, ev)

    # ------------------------------------------------------------------ #
    ## Theming
    # ------------------------------------------------------------------ #
    def applyColors(self, accent=None, text=None, muted=None, border=None,
                    surface=None, scrim=None):
        if accent is not None: self._c_accent = QColor(accent)
        if text is not None: self._c_text = QColor(text)
        if muted is not None: self._c_muted = QColor(muted)
        if border is not None: self._c_border = QColor(border)
        if surface is not None: self._c_surface = QColor(surface)
        if scrim is not None: self._c_scrim = QColor(scrim)
        self._restyle()
        self.update()

    def _restyle(self):
        c = self._c
        self._bubble.setStyleSheet(
            "QFrame#onboardingBubble { background: %s; border: 1px solid %s; border-radius: 14px; }"
            "QLabel#onboardingTitle { background: transparent; color: %s; font-size: 15px; font-weight: 800; }"
            "QLabel#onboardingText { background: transparent; color: %s; font-size: 13px; }"
            "QLabel#onboardingCounter { background: transparent; color: %s; font-size: 12px; font-weight: 600; }"
            "QPushButton#onboardingPrimary { background: %s; color: %s; border: 0; border-radius: 9px; padding: 6px 16px; font-size: 13px; font-weight: 700; }"
            "QPushButton#onboardingGhost { background: transparent; color: %s; border: 1px solid %s; border-radius: 9px; padding: 6px 14px; font-size: 13px; font-weight: 600; }"
            "QPushButton#onboardingGhost:hover { border-color: %s; color: %s; }"
            % (c.surface.name(), c.border.name(), c.text.name(), c.muted.name(),
               c.muted.name(), c.accent.name(), ON_ACCENT, c.muted.name(), c.border.name(),
               c.accent.name(), c.accent.name()))

    @property
    def _c(self):
        from types import SimpleNamespace
        return SimpleNamespace(accent=self._c_accent, text=self._c_text, muted=self._c_muted,
                               border=self._c_border, surface=self._c_surface, scrim=self._c_scrim)

    # -- properties --
    @Property(int)
    def scrimAlpha(self):
        return self._scrim_alpha

    @scrimAlpha.setter
    def scrimAlpha(self, value):
        self._scrim_alpha = int(value)
        self.update()

    @Property(QColor)
    def accent(self):
        return QColor(self._c_accent)

    @accent.setter
    def accent(self, value):
        self._c_accent = QColor(value)
        self._restyle()
        self.update()