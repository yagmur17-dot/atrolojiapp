"""City search (geocoding) and coordinate -> timezone lookup.

City search uses Photon (OpenStreetMap data, supports search-as-you-type).
Note: the public photon.komoot.io server is for fair use only. Before heavy
production traffic, self-host Photon or switch to an offline city dataset
(e.g. GeoNames cities15000). The public Nominatim server must NOT be used for
autocomplete per its usage policy, which is why Photon is used here.
"""

from __future__ import annotations

from functools import lru_cache

import httpx
from timezonefinder import TimezoneFinder

from app.core.config import settings

_PLACE_TYPES = {"city", "town", "village", "municipality", "hamlet", "suburb"}


@lru_cache(maxsize=1)
def _tf() -> TimezoneFinder:
    # Loading the timezone polygons is slow, so keep a single instance.
    return TimezoneFinder()


def timezone_for(lat: float, lng: float) -> str | None:
    return _tf().timezone_at(lat=lat, lng=lng)


def _normalize(query: str) -> str:
    return " ".join(query.strip().split()).casefold()


@lru_cache(maxsize=2048)
def _search_cached(query: str, limit: int) -> tuple[dict, ...]:
    params = {"q": query, "limit": limit * 2, "osm_tag": "place"}
    headers = {"User-Agent": settings.http_user_agent}
    resp = httpx.get(settings.photon_url, params=params, headers=headers, timeout=8.0)
    resp.raise_for_status()

    results: list[dict] = []
    seen: set[tuple[str, float, float]] = set()
    for feature in resp.json().get("features", []):
        props = feature.get("properties", {})
        if props.get("osm_value") not in _PLACE_TYPES:
            continue
        lng, lat = feature["geometry"]["coordinates"]
        key = (props.get("name", ""), round(lat, 2), round(lng, 2))
        if key in seen:
            continue
        seen.add(key)

        label_parts = [props.get("name"), props.get("state"), props.get("country")]
        results.append(
            {
                "name": props.get("name"),
                "label": ", ".join(p for p in label_parts if p),
                "country_code": (props.get("countrycode") or "").upper(),
                "lat": lat,
                "lng": lng,
                "tz_str": timezone_for(lat, lng),
            }
        )
        if len(results) >= limit:
            break
    return tuple(results)


def search_cities(query: str, limit: int = 8) -> list[dict]:
    q = _normalize(query)
    if len(q) < 2:
        return []
    return list(_search_cached(q, limit))
