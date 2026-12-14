from datetime import datetime
from unittest import TestCase
from unittest.mock import Mock


def at(hour, minute=0):
    return datetime(2026, 12, 7, hour, minute)


class BookingTestCase(TestCase):
    def setUp(self):
        from booking.service import BookingService

        self.now = at(9)
        self.notifier = Mock(spec=["notify"])
        self.service = BookingService(
            rooms=["A", "B"], notifier=self.notifier, now=lambda: self.now
        )
