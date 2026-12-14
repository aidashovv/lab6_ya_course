from booking.models import Booking


class BookingRepository:
    def __init__(self, rooms):
        self.rooms = set(rooms)
        self._bookings: dict[int, Booking] = {}

    def next_id(self) -> int:
        return len(self._bookings) + 1

    def save(self, booking: Booking) -> None:
        self._bookings[booking.id] = booking

    def get(self, booking_id: int) -> Booking:
        return self._bookings[booking_id]

    def list_bookings(self, room_id: str) -> list[Booking]:
        return [booking for booking in self._bookings.values() if booking.room_id == room_id]
