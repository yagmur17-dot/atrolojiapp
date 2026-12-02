from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Doğum haritası, sinastri ve transit hesaplama API'si. Eğlence amaçlıdır.\n\n"
        "Hesaplamalar Kerykeion ve Swiss Ephemeris (Astrodienst) ile yapılır. "
        f"AGPL-3.0 lisanslıdır; kaynak kod: {settings.source_code_url}"
    ),
    license_info={"name": "AGPL-3.0", "url": "https://www.gnu.org/licenses/agpl-3.0.html"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err.get("loc", []) if p != "body")
        msg = str(err.get("msg", "")).removeprefix("Value error, ")
        details.append({"alan": field, "mesaj": msg})
    return JSONResponse(status_code=422, content={"hata": "Girilen bilgilerde hata var.", "detaylar": details})


@app.get("/source", tags=["sistem"], summary="Kaynak kod (AGPL gereği)")
def source() -> dict:
    return {"license": "AGPL-3.0", "source_code_url": settings.source_code_url}


app.include_router(router)
