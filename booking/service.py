from dataclasses import replace
from datetime import datetime

from booking.models import ACTIVE, CANCELLED, Booking
from booking.repository import BookingRepository
from booking.rules import overlaps, validate_interval


class BookingService:
    def __init__(self, rooms, notifier, now=datetime.now):
        self._repo = BookingRepository(rooms)
        self._notifier = notifier
        self._now = now

    def create(self, room_id: str, user_id: str, start: datetime, end: datetime) -> Booking:
        validate_interval(start, end)
        if room_id not in self._repo.rooms:
            raise ValueError("Комната не найдена")
        for existing in self.list_bookings(room_id):
            if existing.status == ACTIVE and overlaps(start, end, existing.start, existing.end):
                raise ValueError("Комната занята")

        booking = Booking(self._repo.next_id(), room_id, user_id, start, end)
        self._repo.save(booking)
        self._notifier.notify(
            booking_id=booking.id, user_id=user_id, room_id=room_id, start=start, end=end
        )
        return booking

    def get(self, booking_id: int) -> Booking:
        return self._repo.get(booking_id)

    def list_bookings(self, room_id: str) -> list[Booking]:
        return self._repo.list_bookings(room_id)

    def cancel(self, booking_id: int, user_id: str) -> Booking:
        booking = self.get(booking_id)
        if booking.user_id != user_id:
            raise ValueError("Отменить бронь может только владелец")
        if booking.status != ACTIVE or self._now() >= booking.start:
            raise ValueError("Отменить можно только активную бронь до её начала")

        cancelled = replace(booking, status=CANCELLED)
        self._repo.save(cancelled)
        return cancelled
