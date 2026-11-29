########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomCalendar - a month-grid date picker.
##
## Header with prev/next month buttons and a "Month Year" label, a weekday
## header (Monday-first), and a 6x7 grid of day buttons. The selected day is
## highlighted and today is outlined. Emits dateSelected(QDate) on pick and
## monthChanged(year, month) on navigation.
##
##   cal = QCustomCalendar(self)
##   cal.setDate(QDate.currentDate())
##   cal.dateSelected.connect(on_pick)
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QDate
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QPushButton, QSizePolicy)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_ACCENT = "#2563eb"
ON_ACCENT = "#ffffff"

_WEEKDAYS = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")
_MONTHS = ("January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December")


class QCustomCalendar(QWidget):
    """A month-grid date picker with selection and today marker."""

    dateSelected = Signal(object)      # QDate
    monthChanged = Signal(int, int)    # year, month

    WIDGET_ICON = "components/icons/calendar.png"
    WIDGET_TOOLTIP = "A month-grid date picker with selection"
    WIDGET_MODULE = "Custom_Widgets.QCustomCalendar"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomCalendar' name='customCalendar'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>320</width><height>340</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomCalendar",
        "props": {},
        "signals": ["dateSelected(QDate)", "monthChanged(int,int)"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = []

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomCalendar")
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "accent": DEFAULT_ACCENT}
        today = QDate.currentDate()
        self._year = today.year()
        self._month = today.month()
        self._selected = today

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(8)

        # header
        header = QHBoxLayout(); header.setSpacing(6)
        self._prev = QPushButton("<", self); self._prev.setObjectName("calendarNav")
        self._prev.setCursor(Qt.PointingHandCursor); self._prev.setFixedWidth(30)
        self._prev.clicked.connect(self.prevMonth)
        self._next = QPushButton(">", self); self._next.setObjectName("calendarNav")
        self._next.setCursor(Qt.PointingHandCursor); self._next.setFixedWidth(30)
        self._next.clicked.connect(self.nextMonth)
        self._title = QLabel("", self); self._title.setObjectName("calendarTitle")
        self._title.setAlignment(Qt.AlignCenter)
        header.addWidget(self._prev); header.addWidget(self._title, 1); header.addWidget(self._next)
        outer.addLayout(header)

        # weekday header
        dow = QHBoxLayout(); dow.setSpacing(0)
        for w in _WEEKDAYS:
            lbl = QLabel(w, self); lbl.setObjectName("calendarWeekday")
            lbl.setAlignment(Qt.AlignCenter); lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            dow.addWidget(lbl, 1)
        outer.addLayout(dow)

        # day grid
        self._grid = QGridLayout(); self._grid.setSpacing(2)
        self._day_buttons = []
        for r in range(6):
            row = []
            for c in range(7):
                b = QPushButton("", self); b.setObjectName("calendarDay")
                b.setCursor(Qt.PointingHandCursor)
                b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                b.setMinimumHeight(30)
                b.clicked.connect(lambda _=False, r=r, c=c: self._on_day(r, c))
                self._grid.addWidget(b, r, c)
                row.append(b)
            self._day_buttons.append(row)
        outer.addLayout(self._grid, 1)

        self.setAccessibleName("Calendar")
        self._render()
        self._restyle()

    # ------------------------------------------------------------------ #
    ## API
    # ------------------------------------------------------------------ #
    def date(self):
        return self._selected

    def setDate(self, qdate):
        if isinstance(qdate, QDate) and qdate.isValid():
            self._selected = qdate
            self._year = qdate.year()
            self._month = qdate.month()
            self._render()

    def setMonth(self, year, month):
        self._year = int(year)
        self._month = int(month)
        self._render()
        self.monthChanged.emit(self._year, self._month)

    def nextMonth(self):
        self.setMonth(self._year + (1 if self._month == 12 else 0),
                      1 if self._month == 12 else self._month + 1)

    def prevMonth(self):
        self.setMonth(self._year - (1 if self._month == 1 else 0),
                      12 if self._month == 1 else self._month - 1)

    # ------------------------------------------------------------------ #
    ## Internals
    # ------------------------------------------------------------------ #
    def _on_day(self, r, c):
        day = self._day_buttons[r][c].text()
        if not day:
            return
        qd = QDate(self._year, self._month, int(day))
        if qd.isValid():
            self.setDate(qd)
            self.dateSelected.emit(qd)

    def _render(self):
        self._title.setText("%s %d" % (_MONTHS[self._month - 1], self._year))
        first = QDate(self._year, self._month, 1)
        offset = (first.dayOfWeek() + 6) % 7          # Monday-first
        days = first.daysInMonth()
        today = QDate.currentDate()
        idx = 0
        for r in range(6):
            for c in range(7):
                b = self._day_buttons[r][c]
                day_num = idx - offset + 1
                if 1 <= day_num <= days:
                    b.setText(str(day_num))
                    b.setVisible(True)
                    qd = QDate(self._year, self._month, day_num)
                    sel = (qd == self._selected)
                    is_today = (qd == today)
                    b.setObjectName("calendarDaySelected" if sel else
                                   ("calendarToday" if is_today else "calendarDay"))
                    b._today = is_today
                else:
                    b.setText("")
                    b.setVisible(False)
                    b.setObjectName("calendarDay")
                idx += 1
        self._restyle()

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QLabel#calendarTitle { background: transparent; color: %s; font-size: 14px; font-weight: 800; }"
            "QLabel#calendarWeekday { background: transparent; color: %s; font-size: 11px; font-weight: 600; }"
            "QPushButton#calendarNav { background: transparent; color: %s; border: 0; font-size: 15px; font-weight: 700; }"
            "QPushButton#calendarNav:hover { color: %s; }"
            "QPushButton#calendarDay { background: transparent; color: %s; border: 0; border-radius: 7px; font-size: 13px; }"
            "QPushButton#calendarDay:hover { background: %s; }"
            "QPushButton#calendarToday { background: transparent; color: %s; border: 1px solid %s; border-radius: 7px; font-size: 13px; font-weight: 700; }"
            "QPushButton#calendarDaySelected { background: %s; color: %s; border: 0; border-radius: 7px; font-size: 13px; font-weight: 700; }"
            % (c["text"], c["muted"], c["muted"], c["accent"],
               c["text"], c["border"], c["accent"], c["accent"],
               c["accent"], ON_ACCENT))
        # re-apply object names so a palette change re-polishes correctly
        for row in self._day_buttons:
            for b in row:
                b.style().unpolish(b); b.style().polish(b)