"""QCustomOnboarding - coach-mark tour with target highlights.

Headless construction, step navigation, signal flow, and a paint smoke test
(scrim + highlight must render pixels)."""

from qtpy.QtWidgets import QWidget, QPushButton


def _paints(w, size=(420, 320)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestOnboarding:
    def _tour(self, host):
        from Custom_Widgets.QCustomOnboarding import QCustomOnboarding
        host.show()
        t = QCustomOnboarding(host)
        b1 = QPushButton("One", host); b1.setGeometry(20, 20, 120, 40)
        b2 = QPushButton("Two", host); b2.setGeometry(20, 90, 120, 40)
        t.addStep(b1, "First", "Do this")
        t.addStep(b2, "Second", "Then this")
        return t, b1, b2

    def test_construct(self, qapp):
        from Custom_Widgets.QCustomOnboarding import QCustomOnboarding
        t = QCustomOnboarding()
        assert t.currentStep() == -1
        assert t.scrimAlpha == 140

    def test_start_and_navigate(self, qapp):
        host = QWidget(); host.resize(400, 300)
        t, _, _ = self._tour(host)
        steps = []
        t.stepChanged.connect(steps.append)
        t.start()
        assert t.isVisible() and t.currentStep() == 0
        t.next()
        assert t.currentStep() == 1
        t.prev()
        assert t.currentStep() == 0
        assert steps == [0, 1, 0]

    def test_finish_and_skip(self, qapp):
        host = QWidget(); host.resize(400, 300)
        t, _, _ = self._tour(host)
        done = []
        t.finished.connect(lambda: done.append("fin"))
        t.start(); t.next(); t.next()      # last step -> Finish
        assert done == ["fin"] and not t.isVisible()

        skipped = []
        t.skipped.connect(lambda: skipped.append("skip"))
        t.start(); t.skip()
        assert skipped == ["skip"] and not t.isVisible()

    def test_paints(self, qapp):
        host = QWidget(); host.resize(420, 320)
        t, _, _ = self._tour(host)
        t.start()
        assert _paints(t)