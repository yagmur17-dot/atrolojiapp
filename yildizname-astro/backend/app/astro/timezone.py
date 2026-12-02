"""Local birth time -> UTC conversion with historical DST handling.

Uses the IANA tz database (zoneinfo), which contains Turkey's full history
(e.g. EET/EEST until 2016, permanent UTC+3 since 2016-09-07).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class InvalidLocalTimeError(ValueError):
    """Raised when a local time does not exist (skipped by a DST jump)."""


class UnknownTimezoneError(ValueError):
    """Raised when the timezone name is not in the IANA database."""


@dataclass(frozen=True)
class UtcConversion:
    utc: datetime
    utc_offset_hours: float
    is_dst: bool
    ambiguous: bool  # local time occurred twice (DST end); first occurrence used


def get_zone(tz_str: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_str)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise UnknownTimezoneError(f"Bilinmeyen saat dilimi: {tz_str}") from exc


def local_to_utc(birth_date: date, birth_time: time, tz_str: str) -> UtcConversion:
    zone = get_zone(tz_str)
    naive = datetime.combine(birth_date, birth_time)

    first = naive.replace(tzinfo=zone, fold=0)
    second = naive.replace(tzinfo=zone, fold=1)

    # Non-existent time: round-tripping through UTC changes the wall clock.
    roundtrip = first.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
    if roundtrip != naive:
        raise InvalidLocalTimeError(
            f"{naive:%d.%m.%Y %H:%M} bu saat diliminde yaşanmamış bir saat "
            "(yaz saati geçişinde saatler ileri alınmış). Lütfen doğum saatini kontrol edin."
        )

    ambiguous = first.utcoffset() != second.utcoffset()
    offset = first.utcoffset()
    dst = first.dst()

    return UtcConversion(
        utc=first.astimezone(timezone.utc),
        utc_offset_hours=offset.total_seconds() / 3600 if offset else 0.0,
        is_dst=bool(dst and dst.total_seconds() != 0),
        ambiguous=ambiguous,
    )
