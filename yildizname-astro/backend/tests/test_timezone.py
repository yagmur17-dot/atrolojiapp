from datetime import date, time

import pytest

from app.astro.timezone import (
    InvalidLocalTimeError,
    UnknownTimezoneError,
    local_to_utc,
)

IST = "Europe/Istanbul"


@pytest.mark.parametrize(
    "d, expected_offset",
    [
        (date(1975, 1, 15), 2), (date(1975, 7, 15), 3),
        (date(1985, 1, 15), 2), (date(1985, 7, 15), 3),
        (date(2000, 1, 15), 2), (date(2000, 7, 15), 3),
        (date(2015, 1, 15), 2),
        # Turkey stayed on UTC+3 permanently from 7 Sep 2016
        (date(2017, 1, 15), 3), (date(2020, 7, 15), 3),
    ],
)
def test_turkey_historical_offsets(d, expected_offset):
    conv = local_to_utc(d, time(12, 0), IST)
    assert conv.utc_offset_hours == expected_offset
    assert conv.utc.hour == 12 - expected_offset


def test_nonexistent_time_raises():
    # 29 Mar 2015 clocks jumped 03:00 -> 04:00 in Turkey
    with pytest.raises(InvalidLocalTimeError):
        local_to_utc(date(2015, 3, 29), time(3, 30), IST)


def test_ambiguous_time_flagged():
    # 8 Nov 2015 clocks went back 04:00 -> 03:00, so 03:30 happened twice
    conv = local_to_utc(date(2015, 11, 8), time(3, 30), IST)
    assert conv.ambiguous
    assert conv.utc_offset_hours == 3  # first occurrence (summer time)


def test_normal_time_not_ambiguous():
    assert not local_to_utc(date(2015, 11, 9), time(3, 30), IST).ambiguous


def test_unknown_timezone():
    with pytest.raises(UnknownTimezoneError):
        local_to_utc(date(2000, 1, 1), time(12, 0), "Mars/Olympus")
