from datetime import date, time

import pytest

pytest.importorskip("kerykeion")

from app.astro.chart import BirthInput, natal_chart, synastry  # noqa: E402

# Kerykeion docs example: 15 Jul 1990 10:30 Rome -> Sun ~22.6° Cancer
ROME = dict(lat=41.9028, lng=12.4964, tz_str="Europe/Rome")


def _person(t=time(10, 30), **kw):
    data = dict(name="Test", birth_date=date(1990, 7, 15), birth_time=t, **ROME)
    data.update(kw)
    return BirthInput(**data)


def test_sun_position_matches_reference():
    res = natal_chart(_person(), include_svg=False)
    sun = next(p for p in res["points"] if p["id"] == "Sun")
    assert sun["sign"] == "Can"
    assert sun["sign_tr"] == "Yengeç"
    assert sun["degree"] == pytest.approx(22.6, abs=0.1)


def test_full_chart_has_houses_and_angles():
    res = natal_chart(_person(), include_svg=False)
    assert len(res["houses"]) == 12
    assert res["angles"]["ascendant"] is not None
    assert len(res["points"]) >= 10
    assert all(a["aspect"] in {"conjunction", "opposition", "trine", "square", "sextile"} for a in res["aspects"])


def test_unknown_time_hides_houses():
    res = natal_chart(_person(t=None), include_svg=False)
    assert res["time_known"] is False
    assert res["houses"] == []
    assert res["angles"] is None
    assert all(p["house"] is None for p in res["points"])
    assert res["warnings"]


def test_svg_generated():
    res = natal_chart(_person(), include_svg=True)
    assert res["svg"] and res["svg"].lstrip().startswith("<")


def test_synastry_score_range():
    res = synastry(_person(name="A"), _person(name="B", birth_date=date(1988, 3, 2)))
    assert 0 <= res["harmony_score"] <= 100
