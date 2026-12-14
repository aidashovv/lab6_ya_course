import json
from dataclasses import asdict
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from urllib.parse import unquote, urlsplit

from booking.models import Booking


def booking_json(booking: Booking) -> dict:
    return {
        **asdict(booking),
        "start": booking.start.isoformat(),
        "end": booking.end.isoformat(),
    }


def required_text(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Поле {field} должно быть непустой строкой")
    return value


class BookingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.handle_request("GET")

    def do_POST(self):
        self.handle_request("POST")

    def handle_request(self, method):
        path = urlsplit(self.path).path.strip("/")
        parts = [unquote(part) for part in path.split("/")]
        try:
            status, data = self.dispatch(method, parts)
        except KeyError:
            status, data = 404, {"error": "Бронь не найдена"}
        except ValueError as error:
            status, data = 400, {"error": str(error)}

        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def dispatch(self, method, parts):
        service = self.server.booking_service
        match method, parts:
            case "POST", ["bookings"]:
                data = self.read_json()
                booking = service.create(
                    required_text(data, "room_id"),
                    required_text(data, "user_id"),
                    datetime.fromisoformat(required_text(data, "start")),
                    datetime.fromisoformat(required_text(data, "end")),
                )
                return 201, booking_json(booking)
            case "GET", ["bookings", booking_id]:
                return 200, booking_json(service.get(int(booking_id)))
            case "GET", ["rooms", room_id, "bookings"]:
                return 200, [booking_json(booking) for booking in service.list_bookings(room_id)]
            case "POST", ["bookings", booking_id, "cancel"]:
                data = self.read_json()
                booking = service.cancel(int(booking_id), required_text(data, "user_id"))
                return 200, booking_json(booking)
            case _:
                return 404, {"error": "Маршрут не найден"}

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= 16_384:
            raise ValueError("Размер JSON должен быть от 1 до 16384 байт")
        try:
            data = json.loads(self.rfile.read(length))
        except (UnicodeError, ValueError) as error:
            raise ValueError("Некорректный JSON") from error
        if not isinstance(data, dict):
            raise ValueError("Ожидается JSON-объект")
        return data
