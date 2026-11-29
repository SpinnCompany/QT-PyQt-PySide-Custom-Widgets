"""QCustomPdfViewer - PDF page viewer with graceful fallback.

Headless construction and navigation. Rendering is only exercised when QtPdf is
installed; otherwise the widget must degrade to a message without raising."""

from qtpy.QtWidgets import QWidget


def _paints(w, size=(360, 420)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestPdfViewer:
    def test_construct(self, qapp):
        from Custom_Widgets.QCustomPdfViewer import QCustomPdfViewer
        v = QCustomPdfViewer()
        assert v.pageCount() == 0
        assert v.currentPage() == 0

    def test_load_missing_is_safe(self, qapp):
        from Custom_Widgets.QCustomPdfViewer import QCustomPdfViewer
        v = QCustomPdfViewer()
        # Must not raise whether or not QtPdf is available.
        n = v.load("/nonexistent/file.pdf")
        assert n == 0
        assert v.pageCount() == 0

    def test_navigation_noop_when_empty(self, qapp):
        from Custom_Widgets.QCustomPdfViewer import QCustomPdfViewer
        v = QCustomPdfViewer()
        v.nextPage(); v.prevPage()      # must be safe no-ops
        assert v.currentPage() == 0

    def test_file_property(self, qapp):
        from Custom_Widgets.QCustomPdfViewer import QCustomPdfViewer
        v = QCustomPdfViewer()
        v.filePath = "/tmp/x.pdf"
        assert v.filePath == "/tmp/x.pdf"

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomPdfViewer import QCustomPdfViewer
        v = QCustomPdfViewer()
        assert _paints(v)