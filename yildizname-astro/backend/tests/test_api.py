import pytest

pytest.importorskip("fastapi")
pytest.importorskip("kerykeion")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)

CANAKKALE = {"lat": 40.1553, "lng": 26.4142, "tz_str": "Europe/Istanbul"}


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_natal_ok():
    body = {"name": "Deneme", "birth_date": "1990-05-15", "birth_time": "14:30",
            "include_svg": False, **CANAKKALE}
    r = client.post("/natal", json=body)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["utc_offset_hours"] == 3
    assert len(data["houses"]) == 12


def test_natal_tz_from_coordinates():
    body = {"birth_date": "2000-01-15", "birth_time": "08:00", "include_svg": False,
            "lat": 40.1553, "lng": 26.4142}
    r = client.post("/natal", json=body)
    assert r.status_code == 200, r.text
    assert r.json()["tz_str"] == "Europe/Istanbul"


def test_nonexistent_time_returns_turkish_error():
    body = {"birth_date": "2015-03-29", "birth_time": "03:30", "include_svg": False, **CANAKKALE}
    r = client.post("/natal", json=body)
    assert r.status_code == 422
    assert "yaşanmamış" in r.json()["detail"]


def test_validation_error_in_turkish():
    r = client.post("/natal", json={"birth_date": "1700-01-01", **CANAKKALE})
    assert r.status_code == 422
    assert r.json()["hata"] == "Girilen bilgilerde hata var."
