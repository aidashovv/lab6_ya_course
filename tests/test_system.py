from support import BookingTestCase, at


class SystemTests(BookingTestCase):
    def test_rebook_after_cancellation(self):
        first = self.service.create("A", "u1", at(12), at(13))
        self.service.cancel(first.id, "u1")
        with self.assertRaises(ValueError):
            self.service.cancel(first.id, "u1")

        second = self.service.create("A", "u2", at(12), at(13))
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(self.service.get(first.id).status, "CANCELLED")
        self.assertEqual(self.service.get(second.id).status, "ACTIVE")
        self.assertEqual(self.notifier.notify.call_count, 2)

    def test_conflict_in_one_room(self):
        first = self.service.create("A", "u1", at(13), at(14))
        with self.assertRaises(ValueError):
            self.service.create("A", "u2", at(13, 30), at(14))
        other = self.service.create("B", "u2", at(13, 30), at(14))
        adjacent = self.service.create("A", "u2", at(14), at(14, 30))

        room_a = self.service.list_bookings("A")
        room_b = self.service.list_bookings("B")
        self.assertCountEqual([b.id for b in room_a], [first.id, adjacent.id])
        self.assertEqual([b.id for b in room_b], [other.id])
        for item in room_a + room_b:
            self.assertEqual(item.status, "ACTIVE")
        calls = self.notifier.notify.call_args_list
        self.assertEqual(
            [c.kwargs["booking_id"] for c in calls], [first.id, other.id, adjacent.id]
        )

    def test_forbidden_cancellations(self):
        created = self.service.create("A", "u1", at(11), at(12))
        for moment, user in [(at(10, 59), "u2"), (at(11), "u1"), (at(11, 1), "u1")]:
            with self.subTest(moment=moment, user=user):
                self.now = moment
                with self.assertRaises(ValueError):
                    self.service.cancel(created.id, user)
                self.assertEqual(self.service.get(created.id).status, "ACTIVE")

    def test_correct_duration(self):
        with self.assertRaises(ValueError):
            self.service.create("A", "u1", at(15), at(15, 29))
        self.assertEqual(self.service.list_bookings("A"), [])
        self.notifier.notify.assert_not_called()

        self.service.create("A", "u1", at(15), at(15, 30))
        bookings = self.service.list_bookings("A")
        self.assertEqual(len(bookings), 1)
        self.assertEqual(bookings[0].status, "ACTIVE")
        self.assertEqual(bookings[0].start, at(15))
        self.assertEqual(bookings[0].end, at(15, 30))
        self.notifier.notify.assert_called_once()
