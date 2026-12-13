import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.routes import (
    router as acceso_perfil_de_estudio_y_administraci_n_de_cuentas_router,
)

app = FastAPI(title="ApunteClave")

origins = [o.strip() for o in os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",") if o.strip()]
origin_regex = os.getenv("BACKEND_CORS_ORIGIN_REGEX", "").strip() or None
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=origin_regex,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

_FIELD_LABELS = {
    "full_name": "nombre",
    "email": "correo electrónico",
    "password": "contraseña",
    "password_confirm": "confirmar contraseña",
    "education_level": "nivel educativo",
    "subjects": "materias de interés",
}


def _spanish_validation_message(field: str, error_type: str) -> str:
    label = _FIELD_LABELS.get(field, field.replace("_", " "))
    if error_type == "missing":
        return f"El campo '{label}' es obligatorio"
    if error_type in {"string_too_short", "too_short", "list_type"}:
        return f"El campo '{label}' no cumple la longitud mínima"
    return f"El campo '{label}' no es válido"


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = []
    for error in exc.errors():
        location = [str(part) for part in error.get("loc", []) if part != "body"]
        field = location[-1] if location else "solicitud"
        errors.append(
            {
                "field": field,
                "loc": location,
                "msg": _spanish_validation_message(field, str(error.get("type", ""))),
                "type": error.get("type"),
            }
        )
    return JSONResponse(status_code=422, content={"detail": errors})


app.include_router(
    acceso_perfil_de_estudio_y_administraci_n_de_cuentas_router,
    prefix="/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas",
    tags=["Acceso, Perfil de Estudio y Administración de Cuentas"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}
