########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomNotificationCenter - a persistent notification inbox.
##
## Unlike the transient QCustomToast (corner toasts that auto-dismiss), this is
## a lasting panel: a header with an unread badge plus "Mark all read" / "Clear"
## actions, and a scrollable list of notification rows. Each row carries a
## severity dot, title, message, time and an unread marker; clicking a row
## emits activated(dict) and marks it read.
##
##   nc = QCustomNotificationCenter(self)
##   nc.addNotification("Payment received", "Invoice #42 paid", variant="success")
##   nc.unreadCount()            # -> 1
##   nc.markAllRead()
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QDate, QTime
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QScrollArea, QFrame, QSizePolicy)

# Severity palette (ALL-CAPS = sanctioned palette constants for the linter).
SEVERITY_INFO = "#2563eb"
SEVERITY_SUCCESS = "#16a34a"
SEVERITY_WARNING = "#d97706"
SEVERITY_DESTRUCTIVE = "#dc2626"
DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_HOVER = "#f1f5f9"
BADGE_TEXT = "#ffffff"

_VARIANTS = ("info", "success", "warning", "destructive")


class _NotificationRow(QFrame):
    """One notification entry. Emits clicked(id) when the body is pressed."""

    clicked = Signal(str)

    def __init__(self, nid, title, message, variant, time_text, read, colors, parent=None):
        super().__init__(parent)
        self._id = nid
        self._read = read
        self.setObjectName("notificationRow")
        self.setCursor(Qt.PointingHandCursor)

        row = QHBoxLayout(self)
        row.setContentsMargins(14, 10, 12, 10)
        row.setSpacing(10)

        # unread / severity dot (painted via QSS, no glyph)
        self._dot = QLabel(self)
        self._dot.setFixedSize(8, 8)
        self._dot.setAlignment(Qt.AlignCenter)
        row.addWidget(self._dot, 0, Qt.AlignTop)

        text = QVBoxLayout()
        text.setContentsMargins(0, 0, 0, 0)
        text.setSpacing(2)
        self._title = QLabel(title, self)
        self._title.setObjectName("notificationTitle")
        self._title.setWordWrap(True)
        text.addWidget(self._title)
        self._message = QLabel(message, self)
        self._message.setObjectName("notificationMessage")
        self._message.setWordWrap(True)
        self._message.setVisible(bool(message))
        text.addWidget(self._message)
        row.addLayout(text, 1)

        self._time = QLabel(time_text, self)
        self._time.setObjectName("notificationTime")
        row.addWidget(self._time, 0, Qt.AlignTop)

        self._colors = colors
        self._variant = variant if variant in _VARIANTS else "info"
        self._apply_style()

    def _apply_style(self):
        c = self._colors
        accent = c["severity"].get(self._variant, SEVERITY_INFO)
        self._dot.setStyleSheet(
            "background: %s; border-radius: 4px;" % (accent if not self._read else c["border"]))
        self._title.setStyleSheet(
            "background: transparent; color: %s; font-size: 13px; font-weight: %s;"
            % (c["text"], 800 if not self._read else 600))
        self._message.setStyleSheet(
            "background: transparent; color: %s; font-size: 12px;" % c["muted"])
        self._time.setStyleSheet(
            "background: transparent; color: %s; font-size: 11px;" % c["muted"])
        self.setStyleSheet(
            "QFrame#notificationRow { background: %s; border: 1px solid %s; border-radius: 10px; }"
            "QFrame#notificationRow:hover { background: %s; }"
            % (c["surface"], c["border"], c["hover"]))

    def setRead(self, read):
        self._read = bool(read)
        self._apply_style()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self._id)
        super().mouseReleaseEvent(e)


class QCustomNotificationCenter(QWidget):
    """A persistent, scrollable notification inbox with read/unread state."""

    notificationAdded = Signal(dict)
    unreadCountChanged = Signal(int)
    activated = Signal(dict)
    cleared = Signal()

    WIDGET_ICON = "components/icons/bell.png"
    WIDGET_TOOLTIP = "A persistent notification inbox with read/unread state"
    WIDGET_MODULE = "Custom_Widgets.QCustomNotificationCenter"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomNotificationCenter' name='customNotificationCenter'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>360</width><height>420</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomNotificationCenter",
        "props": {"title": {"type": "string", "default": "Notifications"},
                  "maxVisible": {"type": "int", "default": 50}},
        "signals": ["notificationAdded(dict)", "unreadCountChanged(int)",
                    "activated(dict)", "cleared()"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "title", "kind": "str", "group": "General"},
        {"name": "maxVisible", "kind": "int", "group": "General"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomNotificationCenter")
        self._title_text = "Notifications"
        self._max_visible = 50
        self._next_id = 1
        self._rows = {}          # id -> _NotificationRow
        self._order = []         # ids, newest first

        self._colors = {
            "text": DEFAULT_TEXT, "muted": DEFAULT_MUTED, "border": DEFAULT_BORDER,
            "surface": DEFAULT_SURFACE, "hover": DEFAULT_HOVER,
            "severity": {"info": SEVERITY_INFO, "success": SEVERITY_SUCCESS,
                         "warning": SEVERITY_WARNING, "destructive": SEVERITY_DESTRUCTIVE},
        }

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # header
        header = QFrame(self); header.setObjectName("notificationHeader")
        hl = QHBoxLayout(header); hl.setContentsMargins(16, 12, 12, 12); hl.setSpacing(8)
        self._title = QLabel(self._title_text, header); self._title.setObjectName("notificationTitleText")
        self._badge = QLabel("0", header); self._badge.setObjectName("notificationBadge")
        self._badge.setAlignment(Qt.AlignCenter)
        self._mark_btn = QPushButton("Mark all read", header); self._mark_btn.setObjectName("notificationAction")
        self._mark_btn.setCursor(Qt.PointingHandCursor); self._mark_btn.clicked.connect(self.markAllRead)
        self._clear_btn = QPushButton("Clear", header); self._clear_btn.setObjectName("notificationAction")
        self._clear_btn.setCursor(Qt.PointingHandCursor); self._clear_btn.clicked.connect(self.clear)
        hl.addWidget(self._title); hl.addWidget(self._badge); hl.addStretch(1)
        hl.addWidget(self._mark_btn); hl.addWidget(self._clear_btn)
        outer.addWidget(header)

        # list
        self._scroll = QScrollArea(self); self._scroll.setObjectName("notificationScroll")
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._list = QWidget(); self._list.setObjectName("notificationList")
        self._list_layout = QVBoxLayout(self._list)
        self._list_layout.setContentsMargins(10, 10, 10, 10)
        self._list_layout.setSpacing(8)
        self._list_layout.addStretch(1)
        self._scroll.setWidget(self._list)
        outer.addWidget(self._scroll, 1)

        self._empty = QLabel("You're all caught up.", self._list)
        self._empty.setObjectName("notificationEmpty")
        self._empty.setAlignment(Qt.AlignCenter)
        self._list_layout.insertWidget(0, self._empty)

        self.setAccessibleName("Notifications")
        self._restyle()
        self._update_badge()

    # ------------------------------------------------------------------ #
    ## Public API
    # ------------------------------------------------------------------ #
    def addNotification(self, title, message="", variant="info", read=False, time_text=None):
        nid = str(self._next_id); self._next_id += 1
        if time_text is None:
            now = QTime.currentTime()
            time_text = now.toString("HH:mm")
        row = _NotificationRow(nid, str(title), str(message), variant, time_text, read,
                               self._colors, self._list)
        row.clicked.connect(self._on_row_clicked)
        self._rows[nid] = row
        self._order.insert(0, nid)
        self._list_layout.insertWidget(1, row)
        self._trim()
        self._refresh_empty()
        self._update_badge()
        data = {"id": nid, "title": str(title), "message": str(message),
                "variant": variant, "read": bool(read), "time": time_text}
        self.notificationAdded.emit(data)
        return nid

    def removeNotification(self, nid):
        row = self._rows.pop(str(nid), None)
        if row is None:
            return
        if str(nid) in self._order:
            self._order.remove(str(nid))
        self._list_layout.removeWidget(row)
        row.setParent(None); row.deleteLater()
        self._refresh_empty(); self._update_badge()

    def markAllRead(self):
        for row in self._rows.values():
            row.setRead(True)
        self._update_badge()

    def clear(self):
        for nid in list(self._rows):
            self.removeNotification(nid)
        self.cleared.emit()

    def unreadCount(self):
        return sum(1 for r in self._rows.values() if not r._read)

    def count(self):
        return len(self._rows)

    def setMaxVisible(self, n):
        self._max_visible = max(1, int(n))
        self._trim()

    def _on_row_clicked(self, nid):
        row = self._rows.get(nid)
        if row is not None:
            row.setRead(True)
            self._update_badge()
            self.activated.emit({"id": nid, "title": row._title.text(),
                                 "message": row._message.text()})

    # ------------------------------------------------------------------ #
    ## Internals
    # ------------------------------------------------------------------ #
    def _trim(self):
        # keep only the newest _max_visible rows in the view
        while len(self._order) > self._max_visible:
            old = self._order.pop()           # oldest at the end
            row = self._rows.pop(old, None)
            if row is not None:
                self._list_layout.removeWidget(row)
                row.setParent(None); row.deleteLater()

    def _refresh_empty(self):
        self._empty.setVisible(not self._rows)

    def _update_badge(self):
        n = self.unreadCount()
        self._badge.setText(str(n) if n else "")
        self._badge.setVisible(n > 0)
        self.unreadCountChanged.emit(n)

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QWidget#notificationList { background: transparent; }"
            "QFrame#notificationHeader { background: %s; border-bottom: 1px solid %s; }"
            "QLabel#notificationTitleText { background: transparent; color: %s; font-size: 15px; font-weight: 800; }"
            "QLabel#notificationBadge { background: %s; color: %s; border-radius: 8px; padding: 0 6px; font-size: 11px; font-weight: 700; }"
            "QPushButton#notificationAction { background: transparent; color: %s; border: 0; padding: 4px 6px; font-size: 12px; font-weight: 600; }"
            "QPushButton#notificationAction:hover { color: %s; }"
            "QLabel#notificationEmpty { background: transparent; color: %s; font-size: 13px; padding: 24px; }"
            % (c["surface"], c["border"], c["text"], SEVERITY_INFO, BADGE_TEXT,
               c["muted"], c["text"], c["muted"]))
        # restyle existing rows after a palette change
        for row in self._rows.values():
            row._colors = c
            row._apply_style()

    def applyColors(self, text=None, muted=None, border=None, surface=None, hover=None):
        if text is not None: self._colors["text"] = text
        if muted is not None: self._colors["muted"] = muted
        if border is not None: self._colors["border"] = border
        if surface is not None: self._colors["surface"] = surface
        if hover is not None: self._colors["hover"] = hover
        self._restyle()

    # -- properties --
    @Property(str)
    def title(self):
        return self._title_text

    @title.setter
    def title(self, value):
        self._title_text = str(value)
        self._title.setText(self._title_text)

    @Property(int)
    def maxVisible(self):
        return self._max_visible

    @maxVisible.setter
    def maxVisible(self, value):
        self.setMaxVisible(value)