from datetime import datetime, time, timedelta


def ordered(start: datetime, end: datetime) -> bool:
    return start < end


def in_working_hours(start: datetime, end: datetime) -> bool:
    return start.date() == end.date() and start.time() >= time(8) and end.time() <= time(20)


def valid_duration(duration: timedelta) -> bool:
    return timedelta(minutes=30) <= duration <= timedelta(hours=2)


def overlaps(start: datetime, end: datetime, other_start: datetime, other_end: datetime) -> bool:
    return start < other_end and other_start < end


def validate_interval(start: datetime, end: datetime) -> None:
    if start.tzinfo is not None or end.tzinfo is not None:
        raise ValueError("Укажите местное время офиса без часового пояса")
    if not ordered(start, end):
        raise ValueError("Начало должно быть раньше окончания")
    if not in_working_hours(start, end):
        raise ValueError("Бронь должна целиком укладываться в рабочие часы с 08:00 до 20:00")
    if not valid_duration(end - start):
        raise ValueError("Длительность брони должна быть от 30 до 120 минут")
