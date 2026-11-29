"""QCustomDock - styled QDockWidget with custom title bar.

Headless construction, content view, title property, close signal and a paint
smoke test."""

from qtpy.QtWidgets import QWidget, QMainWindow
from qtpy.QtCore import Qt


def _paints(w, size=(280, 320)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestDock:
    def test_construct(self, qapp):
        from Custom_Widgets.QCustomDock import QCustomDock
        d = QCustomDock("Inspector")
        assert d.title == "Inspector"

    def test_content_view_and_title(self, qapp):
        from Custom_Widgets.QCustomDock import QCustomDock
        d = QCustomDock("Panel")
        host = QWidget()
        d.setContentView(host)
        assert d.contentView() is host
        d.title = "Renamed"
        assert d.title == "Renamed"

    def test_close_signal(self, qapp):
        from Custom_Widgets.QCustomDock import QCustomDock
        win = QMainWindow()
        d = QCustomDock("Inspector", win)
        win.addDockWidget(Qt.RightDockWidgetArea, d)
        got = []
        d.closed.connect(lambda: got.append(True))
        d._on_close()
        assert got == [True]

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomDock import QCustomDock
        d = QCustomDock("Inspector")
        assert _paints(d)