"""HTTP endpoints. Handlers are plain `def` so FastAPI runs the CPU-bound
ephemeris calculations in its thread pool instead of blocking the event loop."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException, Query

from app.astro import chart, geo
from app.astro.timezone import InvalidLocalTimeError, UnknownTimezoneError
from app.schemas import BirthData, City, NatalRequest, SynastryRequest, TransitRequest

router = APIRouter()


def _resolve_tz(b: BirthData) -> str:
    if b.tz_str:
        return b.tz_str
    tz = geo.timezone_for(b.lat, b.lng)
    if not tz:
        raise HTTPException(422, "Bu koordinat için saat dilimi bulunamadı. Lütfen tz_str gönderin.")
    return tz


def _run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except (InvalidLocalTimeError, UnknownTimezoneError) as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/health", tags=["sistem"])
def health() -> dict:
    return {"status": "ok"}


@router.get("/cities", response_model=list[City], tags=["konum"], summary="Şehir arama")
def cities(
    q: str = Query(..., min_length=2, max_length=100, description="Şehir adı, örn. Çanakkale"),
    limit: int = Query(8, ge=1, le=20),
):
    try:
        return geo.search_cities(q, limit)
    except httpx.HTTPError as exc:
        raise HTTPException(502, "Şehir arama servisine şu an ulaşılamıyor, lütfen tekrar deneyin.") from exc


@router.post("/natal", tags=["harita"], summary="Doğum haritası")
def natal(req: NatalRequest) -> dict:
    tz = _resolve_tz(req)
    result = _run(chart.natal_chart, req.to_input(tz), include_svg=req.include_svg)
    result["tz_str"] = tz
    result["city_label"] = req.city_label
    return result


@router.post("/synastry", tags=["harita"], summary="Sinastri (iki kişinin uyumu)")
def synastry(req: SynastryRequest) -> dict:
    a = req.person_a.to_input(_resolve_tz(req.person_a))
    b = req.person_b.to_input(_resolve_tz(req.person_b))
    return _run(chart.synastry, a, b, include_svg=req.include_svg)


@router.post("/transits", tags=["harita"], summary="Transitler (bugünkü gökyüzü ve haritaya etkisi)")
def transits(req: TransitRequest) -> dict:
    person = req.person.to_input(_resolve_tz(req.person))
    return _run(chart.transits, person, when_utc=req.when_utc, include_svg=req.include_svg)
