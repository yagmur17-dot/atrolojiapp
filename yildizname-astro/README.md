# Yıldızname Astro

Türkçe astroloji ve yıldızname uygulaması: doğum haritası, sinastri, transitler ve geleneksel yıldızname hesabı.

> ⚠️ **Eğlence amaçlıdır.** Bu uygulama bilimsel bir öngörü aracı değildir; sağlık, hukuk veya finans kararları için kullanılmamalıdır.

## Özellikler (şu an)
- Doğum haritası: gezegenler, burçlar, dereceler, evler (Placidus / Tam Burç / Koch / Eşit), yükselen, MC, açılar
- Doğum saati bilinmiyorsa güvenli mod (evler ve yükselen gizlenir)
- Tarihsel saat dilimi ve yaz saati desteği (Türkiye'nin 2016 öncesi yaz/kış saatleri dahil)
- Şehir arama + koordinattan otomatik saat dilimi
- Sinastri (iki kişinin uyumu) ve transitler
- Harita çizimi (SVG)

## Hızlı başlangıç (backend)

Python **3.12 veya üstü** gerekir.

```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env        # Windows: copy ..\.env.example .env
uvicorn app.main:app --reload
```

Tarayıcıda **http://localhost:8000/docs** adresini açın; tüm endpoint'leri buradan deneyebilirsiniz.

Testler:
```bash
pytest
```

## Endpoint'ler
| Metot | Yol | Açıklama |
|---|---|---|
| GET | `/health` | Sunucu çalışıyor mu |
| GET | `/cities?q=Çanakkale` | Şehir arama (koordinat + saat dilimi döner) |
| POST | `/natal` | Doğum haritası (JSON + SVG) |
| POST | `/synastry` | İki kişinin uyumu |
| POST | `/transits` | Bugünkü gökyüzü ve doğum haritasına açıları |
| GET | `/source` | Kaynak kod linki (AGPL gereği) |

Örnek `/natal` isteği:
```json
{
  "name": "Ayşe",
  "birth_date": "1990-05-15",
  "birth_time": "14:30",
  "lat": 40.1553,
  "lng": 26.4142,
  "tz_str": "Europe/Istanbul",
  "city_label": "Çanakkale, Türkiye",
  "house_system": "P",
  "include_svg": true
}
```

## Lisans ve atıflar
Bu proje **GNU AGPL-3.0** ile lisanslıdır. Sunucu üzerinden kullanılan sürümler dahil, değiştirilmiş tüm sürümlerin kaynak kodu da AGPL-3.0 altında paylaşılmalıdır.

- [Kerykeion](https://github.com/g-battaglia/kerykeion) (AGPL-3.0)
- Swiss Ephemeris © Astrodienst AG (AGPL-3.0 / profesyonel lisans)
- Şehir verisi: © OpenStreetMap katkıcıları, [Photon](https://photon.komoot.io) üzerinden

---

## English

Turkish astrology & *yıldızname* app: natal charts, synastry, transits and the traditional *ebced*-based yıldızname. Backend: FastAPI + Kerykeion (Swiss Ephemeris). **For entertainment only.** Licensed under **AGPL-3.0**. See the Turkish section above for setup (`pip install -r backend/requirements.txt`, then `uvicorn app.main:app --reload` from `backend/`).
