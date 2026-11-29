"""QCustomFileExplorer - compact directory browser.

Headless construction, navigation (setPath / up), hidden-file toggle, and a
paint smoke test against a real temp directory."""

import os

from qtpy.QtCore import Qt


def _paints(w, size=(360, 420)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestFileExplorer:
    def _tree(self, tmp_path):
        (tmp_path / "sub").mkdir()
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        return tmp_path

    def test_construct_lists_entries(self, qapp, tmp_path):
        from Custom_Widgets.QCustomFileExplorer import QCustomFileExplorer
        root = self._tree(tmp_path)
        fx = QCustomFileExplorer()
        fx.setPath(str(root))
        names = [fx._list.item(i).text() for i in range(fx._list.count())]
        assert "sub/" in names            # folder first, trailing slash
        assert "a.txt" in names and "b.txt" in names
        assert fx.path() == str(root)

    def test_navigate_into_folder_and_up(self, qapp, tmp_path):
        from Custom_Widgets.QCustomFileExplorer import QCustomFileExplorer
        root = self._tree(tmp_path)
        fx = QCustomFileExplorer()
        changed = []
        fx.directoryChanged.connect(changed.append)
        fx.setPath(str(root))
        fx.navigate(str(root / "sub"))
        assert fx.path() == str(root / "sub")
        fx.up()
        assert fx.path() == str(root)
        assert changed

    def test_double_click_file_emits_activated(self, qapp, tmp_path):
        from Custom_Widgets.QCustomFileExplorer import QCustomFileExplorer
        root = self._tree(tmp_path)
        fx = QCustomFileExplorer()
        fx.setPath(str(root))
        got = []
        fx.activated.connect(got.append)
        for i in range(fx._list.count()):
            it = fx._list.item(i)
            if it.text() == "a.txt":
                fx._on_double_click(it)
        assert got and got[0].endswith("a.txt")

    def test_show_hidden_toggle(self, qapp, tmp_path):
        from Custom_Widgets.QCustomFileExplorer import QCustomFileExplorer
        root = self._tree(tmp_path)
        (root / ".hidden").write_text("x")
        fx = QCustomFileExplorer()
        fx.setPath(str(root))
        before = fx._list.count()
        fx.setShowHidden(True)
        assert fx.showHidden is True
        assert fx._list.count() == before + 1

    def test_paints(self, qapp, tmp_path):
        from Custom_Widgets.QCustomFileExplorer import QCustomFileExplorer
        root = self._tree(tmp_path)
        fx = QCustomFileExplorer()
        fx.setPath(str(root))
        assert _paints(fx)