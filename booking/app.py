import argparse
import logging
from http.server import HTTPServer

from booking.http import BookingHandler
from booking.service import BookingService


class LogNotifier:
    def notify(self, *, user_id, booking_id, room_id, start, end):
        logging.info(
            "Уведомление о брони %s для %s: комната %s, %s–%s",
            booking_id, user_id, room_id, start, end,
        )


def main():
    parser = argparse.ArgumentParser(description="Локальный сервис бронирования")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with HTTPServer(("127.0.0.1", args.port), BookingHandler) as server:
        server.booking_service = BookingService(["A", "B"], LogNotifier())
        print(f"http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
