########################################################################
## SPINN DESIGN CODE
# YOUTUBE: (SPINN TV) https://www.youtube.com/@SpinnTV
# WEBSITE: customwidgets.org
########################################################################

########################################################################
## QCustomPropertyEditor - an editable key/value property grid.
##
## A scrollable list of properties, each with a type-aware editor: text for
## strings and ints, a checkbox for bools, a combo for choices, and a swatch
## button (opens a colour dialog) for colours. Reads and writes back through
## value(key) / setValue(key, v); emits valueChanged(key, value) on edit.
##
##   pe = QCustomPropertyEditor(self)
##   pe.addProperty("name", "Widget", "str")
##   pe.addProperty("count", 3, "int")
##   pe.addProperty("enabled", True, "bool")
##   pe.addProperty("accent", "#2563eb", "color")
##   pe.value("count")            # -> 3
##
## Colours come from code via applyColors(...); defaults are ALL-CAPS palette
## constants so the design linter treats them as a sanctioned palette.
########################################################################
from qtpy.QtCore import Qt, Signal, Property
from qtpy.QtGui import QIntValidator, QColor
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                            QCheckBox, QComboBox, QPushButton, QScrollArea,
                            QFrame, QColorDialog)

DEFAULT_TEXT = "#0f172a"
DEFAULT_MUTED = "#64748b"
DEFAULT_BORDER = "#e2e8f0"
DEFAULT_SURFACE = "#ffffff"
DEFAULT_ACCENT = "#2563eb"

_TYPES = ("str", "int", "bool", "color", "choice")


class _PropertyRow(QFrame):
    """Name label + a type-specific editor. Emits changed(value) on edit."""

    changed = Signal(object)

    def __init__(self, key, value, ptype, choices, colors, parent=None):
        super().__init__(parent)
        self._key = key
        self._type = ptype
        self._colors = colors
        self.setObjectName("propertyRow")

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)
        self._name = QLabel(str(key), self)
        self._name.setObjectName("propertyName")
        row.addWidget(self._name, 0)

        if ptype == "bool":
            self._editor = QCheckBox(self); self._editor.setObjectName("propertyBool")
            self._editor.setChecked(bool(value))
            self._editor.stateChanged.connect(lambda _=None: self.changed.emit(self.value()))
        elif ptype == "choice":
            self._editor = QComboBox(self); self._editor.setObjectName("propertyChoice")
            self._editor.addItems([str(c) for c in (choices or [])])
            if str(value) in [str(c) for c in (choices or [])]:
                self._editor.setCurrentText(str(value))
            self._editor.currentTextChanged.connect(lambda _=None: self.changed.emit(self.value()))
        elif ptype == "color":
            self._editor = QPushButton(self); self._editor.setObjectName("propertySwatch")
            self._editor.setCursor(Qt.PointingHandCursor)
            self._editor.setFixedWidth(64)
            self._editor.clicked.connect(self._pick_color)
            self._color = QColor(value if value else DEFAULT_ACCENT)
            self._paint_swatch()
        else:  # str / int
            self._editor = QLineEdit(str(value), self); self._editor.setObjectName("propertyInput")
            if ptype == "int":
                self._editor.setValidator(QIntValidator(self))
            self._editor.textChanged.connect(lambda _=None: self.changed.emit(self.value()))
        row.addWidget(self._editor, 1)

        self._restyle()

    def _pick_color(self):
        c = QColorDialog.getColor(self._color, self, "Choose colour")
        if c.isValid():
            self._color = c
            self._paint_swatch()
            self.changed.emit(self.value())

    def _paint_swatch(self):
        self._editor.setStyleSheet(
            "QPushButton#propertySwatch { background: %s; border: 1px solid %s; border-radius: 6px; }"
            % (self._color.name(), self._colors["border"]))

    def value(self):
        if self._type == "bool":
            return self._editor.isChecked()
        if self._type == "int":
            txt = self._editor.text()
            return int(txt) if txt not in ("", "-") else 0
        if self._type == "color":
            return self._color.name()
        if self._type == "choice":
            return self._editor.currentText()
        return self._editor.text()

    def setValue(self, value):
        if self._type == "bool":
            self._editor.setChecked(bool(value))
        elif self._type == "choice":
            self._editor.setCurrentText(str(value))
        elif self._type == "color":
            self._color = QColor(value if value else DEFAULT_ACCENT)
            self._paint_swatch()
        else:
            self._editor.setText(str(value))

    def _restyle(self):
        c = self._colors
        self.setStyleSheet(
            "QFrame#propertyRow { background: %s; border: 1px solid %s; border-radius: 8px; }"
            % (c["surface"], c["border"]))
        self._name.setStyleSheet(
            "background: transparent; color: %s; font-size: 13px; font-weight: 600;" % c["text"])
        if isinstance(self._editor, QLineEdit):
            self._editor.setStyleSheet(
                "QLineEdit#propertyInput { background: %s; border: 1px solid %s; border-radius: 6px; padding: 4px 8px; color: %s; }"
                % (c["surface"], c["border"], c["text"]))


class QCustomPropertyEditor(QWidget):
    """A scrollable, type-aware key/value property grid."""

    valueChanged = Signal(str, object)

    WIDGET_ICON = "components/icons/settings.png"
    WIDGET_TOOLTIP = "An editable key/value property grid with typed editors"
    WIDGET_MODULE = "Custom_Widgets.QCustomPropertyEditor"
    WIDGET_DOM_XML = """
    <ui language='c++'>
        <widget class='QCustomPropertyEditor' name='customPropertyEditor'>
            <property name='geometry'><rect><x>0</x><y>0</y><width>320</width><height>360</height></rect></property>
        </widget>
    </ui>
    """
    __catalog__ = {
        "name": "QCustomPropertyEditor",
        "props": {},
        "signals": ["valueChanged(QString,object)"],
        # Resolves no token roles by default; use applyColors().
    }

    DESIGNER_CUSTOM_PROPS = []

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("QCustomPropertyEditor")
        self._rows = {}           # key -> _PropertyRow
        self._colors = {"text": DEFAULT_TEXT, "muted": DEFAULT_MUTED,
                        "border": DEFAULT_BORDER, "surface": DEFAULT_SURFACE,
                        "accent": DEFAULT_ACCENT}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self._scroll = QScrollArea(self); self._scroll.setObjectName("propertyScroll")
        self._scroll.setWidgetResizable(True); self._scroll.setFrameShape(QFrame.NoFrame)
        self._list = QWidget(); self._list.setObjectName("propertyList")
        self._list_layout = QVBoxLayout(self._list)
        self._list_layout.setContentsMargins(8, 8, 8, 8)
        self._list_layout.setSpacing(6)
        self._list_layout.addStretch(1)
        self._scroll.setWidget(self._list)
        outer.addWidget(self._scroll)

        self.setAccessibleName("Property editor")
        self._restyle()

    # ------------------------------------------------------------------ #
    ## Public API
    # ------------------------------------------------------------------ #
    def addProperty(self, key, value, ptype="auto", choices=None):
        key = str(key)
        if ptype == "auto" or ptype not in _TYPES:
            ptype = self._infer_type(value)
        row = _PropertyRow(key, value, ptype, choices, self._colors, self._list)
        row.changed.connect(lambda v, k=key: self._on_changed(k, v))
        self._rows[key] = row
        self._list_layout.insertWidget(self._list_layout.count() - 1, row)
        return key

    def removeProperty(self, key):
        row = self._rows.pop(str(key), None)
        if row is not None:
            self._list_layout.removeWidget(row)
            row.setParent(None); row.deleteLater()

    def value(self, key):
        row = self._rows.get(str(key))
        return row.value() if row is not None else None

    def setValue(self, key, value):
        row = self._rows.get(str(key))
        if row is not None:
            row.setValue(value)

    def properties(self):
        return {k: r.value() for k, r in self._rows.items()}

    def clear(self):
        for k in list(self._rows):
            self.removeProperty(k)

    @staticmethod
    def _infer_type(value):
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
            return "int"
        if isinstance(value, QColor):
            return "color"
        return "str"

    def _on_changed(self, key, value):
        self.valueChanged.emit(key, value)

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
            "QWidget#propertyList { background: transparent; }"
            "QScrollArea#propertyScroll { background: %s; border: 0; }" % c["surface"])
        for row in self._rows.values():
            row._colors = c
            row._restyle()