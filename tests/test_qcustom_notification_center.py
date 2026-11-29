"""QCustomNotificationCenter - persistent notification inbox.

Headless construction, add/remove, read/unread + badge, mark-all-read, clear,
max-visible trimming, and a paint smoke test."""

from qtpy.QtWidgets import QWidget


def _paints(w, size=(360, 420)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestNotificationCenter:
    def test_construct_empty(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        assert nc.count() == 0
        assert nc.unreadCount() == 0
        assert nc.title == "Notifications"

    def test_add_and_unread(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        seen = []
        nc.notificationAdded.connect(seen.append)
        nc.addNotification("Payment received", "Invoice #42 paid", variant="success")
        nc.addNotification("Build failed", "See logs", variant="destructive")
        assert nc.count() == 2
        assert nc.unreadCount() == 2
        assert len(seen) == 2 and seen[0]["variant"] == "success"

    def test_click_marks_read_and_emits(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        nid = nc.addNotification("Hello", "World")
        got = []
        nc.activated.connect(got.append)
        nc._on_row_clicked(nid)
        assert nc.unreadCount() == 0
        assert got and got[0]["id"] == nid

    def test_mark_all_read_and_clear(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        nc.addNotification("A", read=False)
        nc.addNotification("B", read=False)
        nc.markAllRead()
        assert nc.unreadCount() == 0
        cleared = []
        nc.cleared.connect(lambda: cleared.append(True))
        nc.clear()
        assert nc.count() == 0 and cleared == [True]

    def test_remove_and_max_visible(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        nc.setMaxVisible(2)
        for i in range(5):
            nc.addNotification("N%d" % i)
        assert nc.count() == 2          # trimmed to newest two
        newest = nc._order[0]
        nc.removeNotification(newest)
        assert nc.count() == 1

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomNotificationCenter import QCustomNotificationCenter
        nc = QCustomNotificationCenter()
        nc.addNotification("Title", "Body text", variant="warning")
        assert _paints(nc)