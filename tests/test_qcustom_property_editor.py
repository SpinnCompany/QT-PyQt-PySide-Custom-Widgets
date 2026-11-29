"""QCustomPropertyEditor - editable key/value property grid.

Headless construction, typed editors, value read/write, change signal, and a
paint smoke test."""

from qtpy.QtGui import QColor


def _paints(w, size=(320, 360)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestPropertyEditor:
    def test_construct_empty(self, qapp):
        from Custom_Widgets.QCustomPropertyEditor import QCustomPropertyEditor
        pe = QCustomPropertyEditor()
        assert pe.properties() == {}

    def test_add_typed_and_read(self, qapp):
        from Custom_Widgets.QCustomPropertyEditor import QCustomPropertyEditor
        pe = QCustomPropertyEditor()
        pe.addProperty("name", "Widget", "str")
        pe.addProperty("count", 3, "int")
        pe.addProperty("enabled", True, "bool")
        pe.addProperty("accent", "#2563eb", "color")
        pe.addProperty("mode", "a", "choice", choices=["a", "b"])
        assert pe.value("name") == "Widget"
        assert pe.value("count") == 3
        assert pe.value("enabled") is True
        assert pe.value("accent") == "#2563eb"
        assert pe.value("mode") == "a"

    def test_set_value_and_signal(self, qapp):
        from Custom_Widgets.QCustomPropertyEditor import QCustomPropertyEditor
        pe = QCustomPropertyEditor()
        pe.addProperty("count", 1, "int")
        got = []
        pe.valueChanged.connect(lambda k, v: got.append((k, v)))
        pe.setValue("count", 9)
        pe._rows["count"].setValue(9)
        pe._rows["count"].changed.emit(pe._rows["count"].value())
        assert pe.value("count") == 9
        assert got and got[-1] == ("count", 9)

    def test_remove_and_clear(self, qapp):
        from Custom_Widgets.QCustomPropertyEditor import QCustomPropertyEditor
        pe = QCustomPropertyEditor()
        pe.addProperty("a", 1, "int")
        pe.addProperty("b", 2, "int")
        pe.removeProperty("a")
        assert set(pe.properties()) == {"b"}
        pe.clear()
        assert pe.properties() == {}

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomPropertyEditor import QCustomPropertyEditor
        pe = QCustomPropertyEditor()
        pe.addProperty("title", "Hello", "str")
        pe.addProperty("flag", False, "bool")
        assert _paints(pe)