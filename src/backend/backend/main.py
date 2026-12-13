import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.routes import (
    router as acceso_perfil_de_estudio_y_administraci_n_de_cuentas_router,
)
from backend.conexi_n_de_la_clave_de_deepseek.routes import (
    router as conexi_n_de_la_clave_de_deepseek_router,
)
from backend.generaci_n_de_material_de_repaso_con_ia.routes import (
    router as generaci_n_de_material_de_repaso_con_ia_router,
)
from backend.materias_y_apuntes_de_estudio.routes import (
    router as materias_y_apuntes_de_estudio_router,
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
    "name": "nombre de la materia",
    "title": "título del apunte",
    "content": "contenido del apunte",
    "note_date": "fecha del apunte",
    "api_key": "API key de DeepSeek",
}

_FIELD_REQUIRED_MESSAGES = {
    "name": "El nombre de la materia es obligatorio",
    "title": "El título del apunte es obligatorio",
    "content": "El contenido del apunte es obligatorio",
    "note_date": "La fecha del apunte es obligatoria",
    "api_key": "La clave es obligatoria",
}


def _spanish_validation_message(field: str, error_type: str) -> str:
    label = _FIELD_LABELS.get(field, field.replace("_", " "))
    if error_type in {"missing", "string_too_short", "too_short", "list_type"}:
        if field in _FIELD_REQUIRED_MESSAGES:
            return _FIELD_REQUIRED_MESSAGES[field]
        if error_type == "missing":
            return f"El campo '{label}' es obligatorio"
        return f"El campo '{label}' no cumple la longitud mínima"
    if error_type in {"date_from_datetime_parsing", "date_type"}:
        return f"El campo '{label}' no es válido"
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

app.include_router(
    materias_y_apuntes_de_estudio_router,
    prefix="/api/materias_y_apuntes_de_estudio",
    tags=["Materias y Apuntes de Estudio"],
)

app.include_router(
    conexi_n_de_la_clave_de_deepseek_router,
    prefix="/api/conexi_n_de_la_clave_de_deepseek",
    tags=["Conexión de la Clave de DeepSeek"],
)

app.include_router(
    generaci_n_de_material_de_repaso_con_ia_router,
    prefix="/api/generaci_n_de_material_de_repaso_con_ia",
    tags=["Generación de Material de Repaso con IA"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}
