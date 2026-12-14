from support import BookingTestCase, at


class ContractTests(BookingTestCase):
    def test_required_values(self):
        created = self.service.create("A", "u1", at(12), at(13))
        self.notifier.notify.assert_called_once()
        data = self.notifier.notify.call_args.kwargs
        self.assertEqual(data["booking_id"], created.id)
        self.assertEqual(data["user_id"], "u1")
        self.assertEqual(data["room_id"], "A")
        self.assertEqual(data["start"], at(12))
        self.assertEqual(data["end"], at(13))

    def test_recipient_and_room(self):
        self.service.create("A", "u1", at(12), at(13))
        self.service.create("B", "u2", at(12), at(13))
        calls = self.notifier.notify.call_args_list
        pairs = [(c.kwargs["user_id"], c.kwargs["room_id"]) for c in calls]
        self.assertEqual(pairs, [("u1", "A"), ("u2", "B")])

    def test_booking_id(self):
        first = self.service.create("A", "u1", at(12), at(13))
        second = self.service.create("A", "u1", at(13), at(14))
        self.assertNotEqual(first.id, second.id)
        calls = self.notifier.notify.call_args_list
        self.assertEqual([c.kwargs["booking_id"] for c in calls], [first.id, second.id])

    def test_meeting_time(self):
        created = self.service.create("A", "u1", at(15, 10), at(15, 55))
        data = self.notifier.notify.call_args.kwargs
        self.assertEqual(data["start"], at(15, 10))
        self.assertEqual(data["end"], at(15, 55))
        self.assertEqual((data["start"], data["end"]), (created.start, created.end))
