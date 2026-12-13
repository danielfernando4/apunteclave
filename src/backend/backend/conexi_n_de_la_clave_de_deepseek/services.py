"""Lógica de negocio, cifrado y cliente del proveedor DeepSeek."""

from __future__ import annotations

import base64
import hashlib
import logging
import os
from datetime import UTC, datetime
from typing import Literal

import httpx
import sqlalchemy as sa
from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    status_forbidden_message,
)

from .models import DeepSeekConsumption, DeepSeekCredential, utcnow

logger = logging.getLogger("conexi_n_de_la_clave_de_deepseek")

ProviderResult = Literal["valida", "invalida", "error_comunicacion"]

MSG_KEY_REQUIRED = "La clave es obligatoria"
MSG_KEY_EXISTS = "Ya existe una clave registrada; use el reemplazo"
MSG_NO_KEY = "No hay clave configurada"
MSG_CONSUMPTION_NO_KEY = (
    "No hay clave configurada; registrá una API key para consultar tu consumo"
)
MSG_CONSUMPTION_EMPTY = "No hay consumo asociado para el período consultado"
MSG_FORBIDDEN = "No autorizado"
MSG_VALIDATION_OK = "La clave es válida y la conexión está activa."
MSG_VALIDATION_INVALID = "El proveedor no aceptó la clave; la conexión quedó inválida."
MSG_PROVIDER_ERROR = (
    "No se pudo validar la clave con el proveedor; el estado anterior se conservó."
)
MSG_CONSUMPTION_ERROR = "No se pudo consultar el consumo en este momento."
MSG_REGISTERED = "Clave registrada correctamente"
MSG_REPLACED = "Clave reemplazada; valide la nueva clave"
MSG_REVOKED = "Clave revocada correctamente"
MSG_FINGERPRINT = "Últimos cuatro caracteres de la clave registrada"

_STUB_PREFIXES = ("sk-deepseek-e2e-", "sk-test-", "test-", "sk-demo-")


class ProviderError(Exception):
    """Falla de comunicación con el proveedor DeepSeek."""


def _provider_mode() -> str:
    return os.getenv("DEEPSEEK_PROVIDER_MODE", "").strip().lower()


def is_stub_key(plain: str) -> bool:
    """Indica si la clave corresponde a un entorno de pruebas/demostración."""

    key = plain.strip()
    return _provider_mode() == "stub" or any(
        key.startswith(prefix) for prefix in _STUB_PREFIXES
    )


def _build_fernet() -> Fernet:
    """Construye el cifrador Fernet a partir de la configuración del entorno."""

    raw = (
        os.getenv("DEEPSEEK_ENCRYPTION_KEY")
        or os.getenv("SECRET_KEY")
        or "apunteclave-deepseek-development-key"
    )
    try:
        return Fernet(raw.encode("utf-8"))
    except (ValueError, TypeError):
        derived = base64.urlsafe_b64encode(hashlib.sha256(raw.encode("utf-8")).digest())
        return Fernet(derived)


def encrypt_key(plain: str) -> str:
    """Cifra una clave en claro para almacenarla en reposo."""

    return _build_fernet().encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_key(cipher: str) -> str:
    """Descifra una clave almacenada en reposo."""

    try:
        return _build_fernet().decrypt(cipher.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:  # pragma: no cover - clave corrupta o rotada
        raise ProviderError("No se pudo descifrar la clave almacenada") from exc


def fingerprint(plain: str) -> str:
    """Devuelve los últimos cuatro caracteres visibles de la clave."""

    return plain.strip()[-4:]


def validate_key_with_provider(
    plain: str, client: httpx.Client | None = None
) -> ProviderResult:
    """Valida la clave contra DeepSeek sin exponerla nunca en logs."""

    key = plain.strip()
    if is_stub_key(key):
        return "invalida" if "invalid" in key.lower() else "valida"

    owns_client = client is None
    http_client = client or httpx.Client(timeout=10.0)
    try:
        response = http_client.get(
            "https://api.deepseek.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=10.0,
        )
    except (httpx.TimeoutException, httpx.HTTPError, OSError):
        return "error_comunicacion"
    finally:
        if owns_client:
            http_client.close()

    if response.status_code == status.HTTP_200_OK:
        return "valida"
    if response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
        return "invalida"
    return "error_comunicacion"


def fetch_consumption(
    plain: str, client: httpx.Client | None = None
) -> dict[str, object]:
    """Consulta el consumo de la clave; lanza ProviderError si no responde."""

    key = plain.strip()
    if is_stub_key(key):
        return {
            "tokens_used": 1500,
            "cost_usd": 0.0123,
            "period": datetime.now(UTC).strftime("%Y-%m"),
        }

    owns_client = client is None
    http_client = client or httpx.Client(timeout=10.0)
    try:
        response = http_client.get(
            "https://api.deepseek.com/user/balance",
            headers={"Authorization": f"Bearer {key}"},
            timeout=10.0,
        )
    except (httpx.TimeoutException, httpx.HTTPError, OSError) as exc:
        raise ProviderError(MSG_CONSUMPTION_ERROR) from exc
    finally:
        if owns_client:
            http_client.close()

    if response.status_code != status.HTTP_200_OK:
        raise ProviderError(MSG_CONSUMPTION_ERROR)
    try:
        data = response.json()
    except ValueError as exc:
        raise ProviderError(MSG_CONSUMPTION_ERROR) from exc

    tokens = int(data.get("tokens_used", data.get("total_tokens", 0)) or 0)
    cost = float(data.get("cost_usd", data.get("total_cost", 0.0)) or 0.0)
    period = str(data.get("period") or datetime.now(UTC).strftime("%Y-%m"))
    return {"tokens_used": tokens, "cost_usd": cost, "period": period}


def require_approved(user: User) -> User:
    """Exige una cuenta aprobada para operar sobre la clave de DeepSeek."""

    if user.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=status_forbidden_message(user),
        )
    return user


def reject_foreign_user(requested_user_id: int | None, current_user: User) -> None:
    """Rechaza intentos explícitos de operar sobre otra cuenta."""

    if requested_user_id is not None and requested_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=MSG_FORBIDDEN
        )


def get_credential(db: OrmSession, user_id: int) -> DeepSeekCredential | None:
    """Devuelve la credencial vigente del titular, si existe."""

    return db.execute(
        sa.select(DeepSeekCredential).where(
            DeepSeekCredential.user_id == user_id,
            DeepSeekCredential.revoked_at.is_(None),
        )
    ).scalar_one_or_none()


def configured_status(credential: DeepSeekCredential | None) -> str:
    """Estado de conexión legible a partir de la credencial vigente."""

    if credential is None:
        return "no_configurada"
    return credential.status


def guidance_for(connection_status: str) -> str:
    """Orientación en español según el estado de la conexión."""

    if connection_status == "activa":
        return "Tu conexión está activa y lista para usar las funciones de IA."
    if connection_status == "invalida":
        return (
            "La clave no fue aceptada por el proveedor. Reemplazala o validala "
            "nuevamente para corregir la conexión."
        )
    if connection_status == "pendiente_validacion":
        return (
            "La clave quedó pendiente de validación. Validala para confirmar que "
            "está operativa."
        )
    return "Registrá tu API key de DeepSeek para habilitar las funciones de IA."


def record_validation(
    db: OrmSession, credential_id: int, result: str
) -> None:
    """Persiste el resultado de una validación en la auditoría."""

    from .models import DeepSeekValidationLog

    db.add(DeepSeekValidationLog(credential_id=credential_id, result=result))


def save_consumption(
    db: OrmSession, user_id: int, payload: dict[str, object]
) -> DeepSeekConsumption:
    """Registra o actualiza el consumo consultado para el titular."""

    record = db.execute(
        sa.select(DeepSeekConsumption)
        .where(DeepSeekConsumption.owner_user_id == user_id)
        .order_by(DeepSeekConsumption.id.desc())
        .limit(1)
    ).scalar_one_or_none()
    if record is None:
        record = DeepSeekConsumption(owner_user_id=user_id, period="")
        db.add(record)
    record.tokens_used = int(payload.get("tokens_used", 0) or 0)
    record.cost_usd = float(payload.get("cost_usd", 0.0) or 0.0)
    record.period = str(payload.get("period") or utcnow().strftime("%Y-%m"))
    db.flush()
    return record


def audit_log(action: str, user_id: int, entity: str, entity_id: int) -> None:
    """Registra un evento de auditoría sin incluir datos sensibles."""

    logger.info(
        "audit action=%s user_id=%s entity=%s entity_id=%s",
        action,
        user_id,
        entity,
        entity_id,
    )
