"""QCustomSearch - search field with icon, clear and shortcut hint.

Headless construction, live text signal, clear, placeholder/shortcut props and
a paint smoke test."""

from qtpy.QtWidgets import QWidget


def _paints(w, size=(280, 40)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 4)
                for x in range(0, img.width(), 4)}) > 3


class TestSearch:
    def test_construct(self, qapp):
        from Custom_Widgets.QCustomSearch import QCustomSearch
        s = QCustomSearch()
        assert s.text() == ""
        assert s.placeholder == "Search..."

    def test_text_signal_and_clear(self, qapp):
        from Custom_Widgets.QCustomSearch import QCustomSearch
        s = QCustomSearch()
        changed = []
        s.searchChanged.connect(changed.append)
        s.setText("hello")
        assert changed and changed[-1] == "hello"
        cleared = []
        s.cleared.connect(lambda: cleared.append(True))
        s.clear()
        assert s.text() == "" and cleared == [True]

    def test_placeholder_and_shortcut(self, qapp):
        from Custom_Widgets.QCustomSearch import QCustomSearch
        s = QCustomSearch()
        s.setPlaceholder("Find...")
        s.setShortcutHint("Ctrl+K")
        assert s.placeholder == "Find..."
        assert s.shortcutHint == "Ctrl+K"
        assert s._hint.isVisibleTo(s)

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomSearch import QCustomSearch
        s = QCustomSearch()
        s.setShortcutHint("Ctrl+K")
        assert _paints(s)