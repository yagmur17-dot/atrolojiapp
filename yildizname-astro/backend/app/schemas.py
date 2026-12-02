from __future__ import annotations

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.astro.chart import BirthInput

HouseSystem = Literal["P", "W", "K", "E"]


class BirthData(BaseModel):
    name: str = Field("Kişi", max_length=80, description="Görünecek isim")
    birth_date: date = Field(..., description="YYYY-AA-GG", examples=["1990-05-15"])
    birth_time: time | None = Field(
        None, description="SS:DD, bilinmiyorsa boş bırakın", examples=["14:30"]
    )
    lat: float = Field(..., ge=-90, le=90, description="Enlem")
    lng: float = Field(..., ge=-180, le=180, description="Boylam")
    tz_str: str | None = Field(
        None,
        description="IANA saat dilimi (örn. Europe/Istanbul). Boşsa koordinattan bulunur.",
        examples=["Europe/Istanbul"],
    )
    city_label: str | None = Field(None, max_length=200, description="Gösterim için şehir adı")
    house_system: HouseSystem = Field("P", description="P=Placidus, W=Tam Burç, K=Koch, E=Eşit")

    @field_validator("birth_date")
    @classmethod
    def _date_range(cls, v: date) -> date:
        if not (date(1800, 1, 1) <= v <= date(2100, 12, 31)):
            raise ValueError("Doğum tarihi 1800 ile 2100 arasında olmalı.")
        return v

    def to_input(self, tz_str: str) -> BirthInput:
        return BirthInput(
            name=self.name,
            birth_date=self.birth_date,
            birth_time=self.birth_time,
            lat=self.lat,
            lng=self.lng,
            tz_str=tz_str,
            house_system=self.house_system,
        )


class NatalRequest(BirthData):
    include_svg: bool = True


class SynastryRequest(BaseModel):
    person_a: BirthData
    person_b: BirthData
    include_svg: bool = False


class TransitRequest(BaseModel):
    person: BirthData
    when_utc: datetime | None = Field(None, description="Boşsa şu an kullanılır")
    include_svg: bool = False


class City(BaseModel):
    name: str | None
    label: str
    country_code: str
    lat: float
    lng: float
    tz_str: str | None
