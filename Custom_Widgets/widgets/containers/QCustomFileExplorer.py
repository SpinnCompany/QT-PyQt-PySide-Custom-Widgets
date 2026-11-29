########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomFileExplorer - a compact directory browser.
##
## A path bar (read-only) with an Up button, and a list of the current
## directory's entries (folders first, then files). Double-click a folder to
## navigate into it, or a file to emit activated(path). Emits
## directoryChanged(path) on every navigation.
##
##   fx = QCustomFileExplorer(self)
##   fx.setPath("/some/dir")
##   fx.activated.connect(open_file)
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property, QDir
from qtpy.QtGui import QColor
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                            QPushButton, QListWidget, QListWidgetItem,
                            QStyle, QFrame)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_ACCENT = "#2563eb"


class QCustomFileExplorer(QWidget):
    """A compact directory browser with a path bar and entry list."""

    activated = Signal(str)
    directoryChanged = Signal(str)

    WIDGET_ICON = "components/icons/folder.png"
    WIDGET_TOOLTIP = "A compact directory browser with path bar and Up"
    WIDGET_MODULE = "Custom_Widgets.QCustomFileExplorer"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomFileExplorer' name='customFileExplorer'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>360</width><height>420</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomFileExplorer",
        "props": {"showHidden": {"type": "bool", "default": False}},
        "signals": ["activated(QString)", "directoryChanged(QString)"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = [
        {"name": "showHidden", "kind": "bool", "group": "General"},
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomFileExplorer")
        self._show_hidden = False
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "accent": DEFAULT_ACCENT}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(8)

        bar = QFrame(self); bar.setObjectName("fileExplorerBar")
        bl = QHBoxLayout(bar); bl.setContentsMargins(8, 8, 8, 8); bl.setSpacing(8)
        self._up = QPushButton("Up", bar); self._up.setObjectName("fileExplorerUp")
        self._up.setCursor(Qt.PointingHandCursor); self._up.clicked.connect(self.up)
        self._path = QLineEdit(bar); self._path.setObjectName("fileExplorerPath")
        self._path.setReadOnly(True)
        bl.addWidget(self._up); bl.addWidget(self._path, 1)
        outer.addWidget(bar)

        self._list = QListWidget(self); self._list.setObjectName("fileExplorerList")
        self._list.setUniformItemSizes(True)
        self._list.itemDoubleClicked.connect(self._on_double_click)
        outer.addWidget(self._list, 1)

        self.setAccessibleName("File explorer")
        self._restyle()
        self.setPath(QDir.currentPath())

    # ------------------------------------------------------------------ #
    ## Public API
    # ------------------------------------------------------------------ #
    def setPath(self, path):
        d = QDir(str(path))
        if not d.exists():
            d = QDir(QDir.currentPath())
        self._dir = d
        self._path.setText(d.absolutePath())
        self._populate()
        self.directoryChanged.emit(d.absolutePath())

    def path(self):
        return self._dir.absolutePath()

    def navigate(self, path):
        self.setPath(path)

    def up(self):
        if self._dir.isRoot():
            return
        self._dir.cdUp()
        self.setPath(self._dir.absolutePath())

    def setShowHidden(self, show):
        self._show_hidden = bool(show)
        self._populate()

    def _populate(self):
        self._list.clear()
        self._up.setEnabled(not self._dir.isRoot())
        f = QDir.Files | QDir.Dirs | QDir.NoDotAndDotDot | QDir.AllDirs
        if self._show_hidden:
            f |= QDir.Hidden
        entries = self._dir.entryInfoList(f, QDir.DirsFirst | QDir.Name)
        style = self.style()
        for info in entries:
            if info.isDir():
                item = QListWidgetItem(info.fileName() + "/")
                item.setIcon(style.standardIcon(QStyle.SP_DirIcon))
                item.setData(Qt.UserRole, info.absoluteFilePath())
            else:
                item = QListWidgetItem(info.fileName())
                item.setIcon(style.standardIcon(QStyle.SP_FileIcon))
                item.setData(Qt.UserRole, info.absoluteFilePath())
            self._list.addItem(item)

    def _on_double_click(self, item):
        target = item.data(Qt.UserRole)
        if not target:
            return
        if QDir(target).exists():
            self.setPath(target)
        else:
            self.activated.emit(target)

    # ------------------------------------------------------------------ #
    ## Theming
    # ------------------------------------------------------------------ #
    def applyColors(self, text=None, muted=None, border=None, surface=None, accent=None):
        if text is not None: self._colors["text"] = text
        if muted is not None: self._colors["muted"] = muted
        if border is not None: self._colors["border"] = border
        if surface is not None: self._colors["surface"] = surface
        if accent is not None: self._colors["accent"] = accent
        self._restyle()

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QFrame#fileExplorerBar { background: %s; border: 1px solid %s; border-radius: 8px; }"
            "QLineEdit#fileExplorerPath { background: transparent; border: 0; color: %s; }"
            "QPushButton#fileExplorerUp { background: transparent; color: %s; border: 0; padding: 2px 8px; font-weight: 600; }"
            "QPushButton#fileExplorerUp:hover { color: %s; }"
            "QListWidget#fileExplorerList { background: %s; border: 1px solid %s; border-radius: 8px; color: %s; }"
            % (c["surface"], c["border"], c["text"], c["muted"], c["accent"],
               c["surface"], c["border"], c["text"]))

    # -- properties --
    @Property(bool)
    def showHidden(self):
        return self._show_hidden

    @showHidden.setter
    def showHidden(self, value):
        self.setShowHidden(value)