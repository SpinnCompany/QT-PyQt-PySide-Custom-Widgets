"""QCustomLoadingOverlay - blocking loading scrim with a spinner + message.

Headless construction, show/hide behaviour, message + colour properties, and a
paint smoke test (the spinner must actually render pixels)."""

from qtpy.QtWidgets import QWidget


def _paints(w, size=(320, 240)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestLoadingOverlay:
    def test_construct_hidden_with_defaults(self, qapp):
        from Custom_Widgets.QCustomLoadingOverlay import QCustomLoadingOverlay
        ov = QCustomLoadingOverlay()
        assert not ov.isVisible()
        assert ov.message == "Loading..."
        assert ov.spinnerSize == 44
        assert ov.scrimAlpha == 110

    def test_show_and_hide(self, qapp):
        from Custom_Widgets.QCustomLoadingOverlay import QCustomLoadingOverlay
        host = QWidget(); host.resize(400, 300); host.show()
        ov = QCustomLoadingOverlay(host)
        ov.showOverlay("Fetching widgets...")
        assert ov.isVisible()
        # follows the parent geometry
        assert ov.geometry() == host.rect()
        ov.hideOverlay()
        assert not ov.isVisible()

    def test_set_message_updates_label(self, qapp):
        from Custom_Widgets.QCustomLoadingOverlay import QCustomLoadingOverlay
        ov = QCustomLoadingOverlay()
        ov.setMessage("Almost there")
        assert ov.message == "Almost there"
        assert ov._label.text() == "Almost there"

    def test_properties_and_colors(self, qapp):
        from Custom_Widgets.QCustomLoadingOverlay import QCustomLoadingOverlay
        ov = QCustomLoadingOverlay()
        ov.spinnerSize = 60
        ov.scrimAlpha = 80
        ov.spinnerColor = "#ff0000"
        ov.trackColor = "#00ff00"
        assert ov.spinnerSize == 60
        assert ov.scrimAlpha == 80
        assert ov.spinnerColor.name() == "#ff0000"
        assert ov.trackColor.name() == "#00ff00"

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomLoadingOverlay import QCustomLoadingOverlay
        ov = QCustomLoadingOverlay()
        ov.showOverlay("Loading")
        assert _paints(ov)
        ov.hideOverlay()