"""QCustomCalendar - month-grid date picker.

Headless construction, month navigation, date selection signal and a paint
smoke test."""

from qtpy.QtCore import QDate


def _paints(w, size=(320, 340)):
    w.resize(*size)
    w.ensurePolished()
    img = w.grab().toImage()
    return len({img.pixel(x, y) for y in range(0, img.height(), 6)
                for x in range(0, img.width(), 6)}) > 3


class TestCalendar:
    def test_construct_today(self, qapp):
        from Custom_Widgets.QCustomCalendar import QCustomCalendar
        cal = QCustomCalendar()
        assert cal.date() == QDate.currentDate()

    def test_month_navigation(self, qapp):
        from Custom_Widgets.QCustomCalendar import QCustomCalendar
        cal = QCustomCalendar()
        y, m = cal._year, cal._month
        changed = []
        cal.monthChanged.connect(lambda a, b: changed.append((a, b)))
        cal.nextMonth()
        assert (cal._year, cal._month) == (y + (1 if m == 12 else 0),
                                           1 if m == 12 else m + 1)
        cal.prevMonth()
        assert (cal._year, cal._month) == (y, m)
        assert changed

    def test_select_day_emits(self, qapp):
        from Custom_Widgets.QCustomCalendar import QCustomCalendar
        cal = QCustomCalendar()
        got = []
        cal.dateSelected.connect(got.append)
        # click the button showing "15" if present this month
        clicked = False
        for row in cal._day_buttons:
            for b in row:
                if b.text() == "15" and b.isVisibleTo(cal):
                    b.click(); clicked = True; break
            if clicked:
                break
        assert clicked
        assert got and got[0].day() == 15

    def test_set_date(self, qapp):
        from Custom_Widgets.QCustomCalendar import QCustomCalendar
        cal = QCustomCalendar()
        cal.setDate(QDate(2024, 3, 9))
        assert cal.date() == QDate(2024, 3, 9)
        assert (cal._year, cal._month) == (2024, 3)

    def test_paints(self, qapp):
        from Custom_Widgets.QCustomCalendar import QCustomCalendar
        cal = QCustomCalendar()
        assert _paints(cal)