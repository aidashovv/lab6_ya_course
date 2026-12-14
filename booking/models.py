from dataclasses import dataclass
from datetime import datetime


ACTIVE = "ACTIVE"
CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Booking:
    id: int
    room_id: str
    user_id: str
    start: datetime
    end: datetime
    status: str = ACTIVE
