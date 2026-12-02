"""Natal, synastry and transit calculations on top of Kerykeion (Swiss Ephemeris).

All astronomy is done here by Kerykeion. The LLM layer (stage 5) only receives
the JSON produced by this module and must never invent positions.

The birth moment is converted to UTC by our own timezone module and passed to
Kerykeion with tz_str="UTC", so DST edge cases are handled in one place.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from typing import Any

from kerykeion import (
    AspectsFactory,
    AstrologicalSubjectFactory,
    ChartDataFactory,
    ChartDrawer,
)

from app.astro import constants as C
from app.astro.timezone import UtcConversion, local_to_utc

NOON = time(12, 0)


@dataclass
class BirthInput:
    name: str
    birth_date: date
    birth_time: time | None  # None = unknown
    lat: float
    lng: float
    tz_str: str
    house_system: str = "P"

    @property
    def time_known(self) -> bool:
        return self.birth_time is not None


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _dms(deg: float) -> str:
    d = int(deg)
    m = int(round((deg - d) * 60))
    if m == 60:
        d, m = d + 1, 0
    return f"{d}°{m:02d}'"


def _house_number(value: Any) -> int | None:
    if value is None:
        return None
    if isinstance(value, int):
        return value
    return C.HOUSE_NAME_TO_NUMBER.get(str(value))


def _serialize_point(p: dict, include_house: bool) -> dict:
    sign = p.get("sign")
    name = p.get("name")
    position = float(p.get("position", 0.0))
    return {
        "id": name,
        "name_tr": C.POINTS_TR.get(name, name),
        "sign": sign,
        "sign_tr": C.SIGNS_TR.get(sign, sign),
        "degree": round(position, 2),
        "degree_text": _dms(position),
        "abs_pos": round(float(p.get("abs_pos", 0.0)), 4),
        "house": _house_number(p.get("house")) if include_house else None,
        "retrograde": bool(p.get("retrograde") or False),
        "element": p.get("element"),
        "quality": p.get("quality"),
    }


def _aspect_dict(a: Any) -> dict:
    return a.model_dump() if hasattr(a, "model_dump") else dict(vars(a))


def _serialize_aspects(
    aspects: list,
    time_known: bool,
    owners: tuple[str, str] | None = None,
) -> list[dict]:
    """owners: labels for p1/p2 in two-chart aspects, e.g. ("natal", "transit")."""
    out = []
    for raw in aspects:
        a = _aspect_dict(raw)
        kind = a.get("aspect")
        if kind not in C.ASPECTS_TR:
            continue
        p1, p2 = a.get("p1_name"), a.get("p2_name")
        if not time_known and ({p1, p2} & C.TIME_SENSITIVE_POINTS):
            continue
        item = {
            "p1": p1,
            "p1_tr": C.POINTS_TR.get(p1, p1),
            "p2": p2,
            "p2_tr": C.POINTS_TR.get(p2, p2),
            "aspect": kind,
            "aspect_tr": C.ASPECTS_TR[kind],
            "orb": round(abs(float(a.get("orbit", 0.0))), 2),
        }
        if owners:
            item["p1_owner"], item["p2_owner"] = owners
        out.append(item)
    out.sort(key=lambda x: x["orb"])
    return out


# --------------------------------------------------------------------------- #
# Subject creation
# --------------------------------------------------------------------------- #

def build_subject(birth: BirthInput):
    """Return (kerykeion_subject, UtcConversion)."""
    local_time = birth.birth_time or NOON
    conv: UtcConversion = local_to_utc(birth.birth_date, local_time, birth.tz_str)
    u = conv.utc
    subject = AstrologicalSubjectFactory.from_birth_data(
        name=birth.name or "Kişi",
        year=u.year,
        month=u.month,
        day=u.day,
        hour=u.hour,
        minute=u.minute,
        lng=birth.lng,
        lat=birth.lat,
        tz_str="UTC",
        online=False,
        houses_system_identifier=birth.house_system,
    )
    return subject, conv


def _now_subject(lat: float, lng: float, when_utc: datetime | None = None):
    u = (when_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    return AstrologicalSubjectFactory.from_birth_data(
        name="Transit",
        year=u.year, month=u.month, day=u.day, hour=u.hour, minute=u.minute,
        lng=lng, lat=lat, tz_str="UTC", online=False,
    )


def _points(dump: dict, include_house: bool) -> list[dict]:
    keys = list(C.PLANET_KEYS)
    node_key = next((k for k in C.NODE_KEYS if dump.get(k)), None)
    if node_key:
        keys.append(node_key)
    keys += [k for k in C.EXTRA_KEYS if dump.get(k)]
    return [_serialize_point(dump[k], include_house) for k in keys if dump.get(k)]


def _angles(dump: dict) -> dict:
    asc = dump.get("ascendant") or dump.get("first_house")
    mc = dump.get("medium_coeli") or dump.get("tenth_house")
    return {
        "ascendant": _serialize_point({**asc, "name": "Ascendant"}, False) if asc else None,
        "midheaven": _serialize_point({**mc, "name": "Medium_Coeli"}, False) if mc else None,
    }


def _houses(dump: dict) -> list[dict]:
    houses = []
    for i, key in enumerate(C.HOUSE_KEYS, start=1):
        h = dump.get(key)
        if not h:
            continue
        sign = h.get("sign")
        houses.append(
            {
                "number": i,
                "sign": sign,
                "sign_tr": C.SIGNS_TR.get(sign, sign),
                "degree": round(float(h.get("position", 0.0)), 2),
                "degree_text": _dms(float(h.get("position", 0.0))),
                "abs_pos": round(float(h.get("abs_pos", 0.0)), 4),
            }
        )
    return houses


def _svg(chart_data, theme: str = "dark") -> str | None:
    try:
        drawer = ChartDrawer(chart_data, theme=theme, chart_language="TR")
    except Exception:  # language/theme not supported in this version
        drawer = ChartDrawer(chart_data)
    return drawer.generate_svg_string()


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def natal_chart(birth: BirthInput, include_svg: bool = True) -> dict:
    subject, conv = build_subject(birth)
    dump = subject.model_dump()
    time_known = birth.time_known

    warnings: list[str] = []
    if not time_known:
        warnings.append(
            "Doğum saati bilinmediği için 12:00 kabul edildi. Yükselen burç, evler ve "
            "MC gösterilmiyor; Ay'ın derecesi birkaç derece sapabilir."
        )
    if conv.ambiguous:
        warnings.append(
            "Bu doğum saati yaz saatinden kışa geçişte iki kez yaşanmış; ilk geçiş "
            "(yaz saati) kabul edildi."
        )

    aspects = AspectsFactory.single_chart_aspects(subject).aspects

    result: dict = {
        "name": birth.name,
        "time_known": time_known,
        "house_system": C.HOUSE_SYSTEMS.get(birth.house_system, birth.house_system),
        "utc": conv.utc.isoformat(),
        "utc_offset_hours": conv.utc_offset_hours,
        "is_dst": conv.is_dst,
        "points": _points(dump, include_house=time_known),
        "angles": _angles(dump) if time_known else None,
        "houses": _houses(dump) if time_known else [],
        "aspects": _serialize_aspects(aspects, time_known),
        "warnings": warnings,
        "svg": None,
    }
    if include_svg:
        result["svg"] = _svg(ChartDataFactory.create_natal_chart_data(subject))
    return result


def synastry(a: BirthInput, b: BirthInput, include_svg: bool = False) -> dict:
    subj_a, _ = build_subject(a)
    subj_b, _ = build_subject(b)
    data = ChartDataFactory.create_synastry_chart_data(subj_a, subj_b)

    both_known = a.time_known and b.time_known
    aspects = _serialize_aspects(data.aspects, both_known, owners=(a.name, b.name))

    raw = sum(C.ASPECT_WEIGHTS.get(x["aspect"], 0) for x in aspects)
    max_abs = sum(abs(C.ASPECT_WEIGHTS.get(x["aspect"], 0)) for x in aspects) or 1
    score = round(50 + 50 * raw / max_abs)

    return {
        "person_a": a.name,
        "person_b": b.name,
        "aspects": aspects,
        "harmony_score": score,
        "harmony_note": "Basit bir gösterge: uyumlu açılar (üçgen, altmışlık, kavuşum) ile "
                        "zorlayıcı açıların (kare, karşıt) oranından hesaplanır.",
        "svg": _svg(data) if include_svg else None,
    }


def transits(birth: BirthInput, when_utc: datetime | None = None, include_svg: bool = False) -> dict:
    natal, _ = build_subject(birth)
    now = _now_subject(birth.lat, birth.lng, when_utc)
    data = ChartDataFactory.create_transit_chart_data(natal, now)

    now_dump = now.model_dump()
    return {
        "date_utc": (when_utc or datetime.now(timezone.utc)).isoformat(),
        "transit_points": _points(now_dump, include_house=False),
        "aspects_to_natal": _serialize_aspects(data.aspects, birth.time_known, owners=("natal", "transit")),
        "svg": _svg(data) if include_svg else None,
    }
