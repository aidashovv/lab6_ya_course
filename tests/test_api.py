from support import BookingTestCase, at


class ApiTests(BookingTestCase):
    def test_create(self):
        created = self.service.create("A", "u1", at(11, 15), at(12))
        self.assertIsNotNone(created.id)
        saved = self.service.get(created.id)
        self.assertEqual(saved.id, created.id)
        self.assertEqual(saved.room_id, "A")
        self.assertEqual(saved.user_id, "u1")
        self.assertEqual(saved.start, at(11, 15))
        self.assertEqual(saved.end, at(12))
        self.assertEqual(saved.status, "ACTIVE")
        self.notifier.notify.assert_called_once()

    def test_find_cancelled_by_id(self):
        first = self.service.create("A", "u1", at(11), at(12))
        self.service.create("B", "u2", at(11), at(12))
        self.service.cancel(first.id, "u1")

        saved = self.service.get(first.id)
        self.assertEqual(saved.id, first.id)
        self.assertEqual(saved.room_id, "A")
        self.assertEqual(saved.user_id, "u1")
        self.assertEqual(saved.status, "CANCELLED")

    def test_room_list(self):
        self.assertEqual(self.service.list_bookings("B"), [])
        self.service.create("A", "u1", at(11), at(12))
        self.service.create("A", "u1", at(12), at(13))
        other = self.service.create("B", "u2", at(11), at(12))

        bookings = self.service.list_bookings("B")
        self.assertEqual([item.id for item in bookings], [other.id])

    def test_cancel_own_future_booking(self):
        created = self.service.create("A", "u1", at(9, 30), at(10))
        self.assertEqual(created.status, "ACTIVE")
        self.service.cancel(created.id, "u1")

        saved = self.service.get(created.id)
        self.assertEqual(saved.status, "CANCELLED")
        self.assertEqual(saved.id, created.id)
        self.assertEqual(saved.room_id, "A")
        self.assertEqual(saved.user_id, "u1")
        self.assertEqual(saved.start, at(9, 30))
        self.assertEqual(saved.end, at(10))
