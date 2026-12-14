from datetime import timedelta
from unittest import TestCase

from support import at


class RuleTests(TestCase):
    def test_start_before_end(self):
        from booking.rules import ordered

        self.assertTrue(ordered(at(12), at(12, 30)))
        self.assertFalse(ordered(at(12), at(12)))
        self.assertFalse(ordered(at(12), at(11, 30)))

    def test_working_hours(self):
        from booking.rules import in_working_hours

        self.assertTrue(in_working_hours(at(8), at(8, 30)))
        self.assertTrue(in_working_hours(at(19, 30), at(20)))
        self.assertFalse(in_working_hours(at(7, 59), at(8, 29)))
        self.assertFalse(in_working_hours(at(19, 31), at(20, 1)))
        self.assertFalse(in_working_hours(at(19, 30), at(20) + timedelta(seconds=1)))
        self.assertFalse(in_working_hours(at(19, 30), at(8, 30) + timedelta(days=1)))

    def test_duration(self):
        from booking.rules import valid_duration

        for minutes, expected in [(29, False), (30, True), (120, True), (121, False)]:
            with self.subTest(minutes=minutes):
                self.assertEqual(valid_duration(timedelta(minutes=minutes)), expected)

    def test_overlap(self):
        from booking.rules import overlaps

        self.assertFalse(overlaps(at(12), at(13), at(11, 30), at(12)))
        self.assertFalse(overlaps(at(12), at(13), at(13), at(13, 30)))
        self.assertTrue(overlaps(at(12), at(13), at(12, 15), at(12, 45)))
        self.assertTrue(overlaps(at(12), at(13), at(12), at(13)))
