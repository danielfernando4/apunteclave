"""Rutas HTTP del módulo de conexión de la clave de DeepSeek."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    get_current_user,
)
from backend.database import get_db

from . import services
from .models import DeepSeekCredential, utcnow
from .schemas import (
    ConfiguredResponse,
    ConnectionStatusResponse,
    ConsumptionResponse,
    KeyPayload,
    KeyRegisteredResponse,
    ValidationResponse,
)

router = APIRouter()


@router.post(
    "/clave", status_code=status.HTTP_201_CREATED, response_model=KeyRegisteredResponse
)
def register_key(
    payload: KeyPayload,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> KeyRegisteredResponse:
    user = services.require_approved(user)
    services.reject_foreign_user(payload.user_id, user)
    if not payload.api_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=services.MSG_KEY_REQUIRED,
        )
    if services.get_credential(db, user.id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_KEY_EXISTS
        )
    credential = DeepSeekCredential(
        user_id=user.id,
        encrypted_key=services.encrypt_key(payload.api_key),
        key_fingerprint=services.fingerprint(payload.api_key),
        status="pendiente_validacion",
    )
    db.add(credential)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_KEY_EXISTS
        ) from None
    db.refresh(credential)
    services.audit_log("register_key", user.id, "deepseek_credential", credential.id)
    return KeyRegisteredResponse(
        status="pendiente_validacion",
        key_fingerprint=credential.key_fingerprint,
        message=services.MSG_REGISTERED,
    )


@router.get("/clave", response_model=ConfiguredResponse)
def key_configured(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ConfiguredResponse:
    user = services.require_approved(user)
    return ConfiguredResponse(
        configured=services.get_credential(db, user.id) is not None
    )


@router.get("/estado", response_model=ConnectionStatusResponse)
def get_status(
    user_id: int | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ConnectionStatusResponse:
    user = services.require_approved(user)
    services.reject_foreign_user(user_id, user)
    credential = services.get_credential(db, user.id)
    connection_status = services.configured_status(credential)
    return ConnectionStatusResponse(
        status=connection_status,
        key_fingerprint=credential.key_fingerprint if credential else None,
        last_validated_at=credential.last_validated_at if credential else None,
        guidance=services.guidance_for(connection_status),
        configured=credential is not None,
    )


@router.put("/clave", response_model=KeyRegisteredResponse)
def replace_key(
    payload: KeyPayload,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> KeyRegisteredResponse:
    user = services.require_approved(user)
    services.reject_foreign_user(payload.user_id, user)
    if not payload.api_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=services.MSG_KEY_REQUIRED,
        )
    credential = services.get_credential(db, user.id)
    if credential is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=services.MSG_NO_KEY
        )
    credential.encrypted_key = services.encrypt_key(payload.api_key)
    credential.key_fingerprint = services.fingerprint(payload.api_key)
    credential.status = "pendiente_validacion"
    credential.last_validated_at = None
    credential.updated_at = utcnow()
    db.commit()
    db.refresh(credential)
    services.audit_log("replace_key", user.id, "deepseek_credential", credential.id)
    return KeyRegisteredResponse(
        status="pendiente_validacion",
        key_fingerprint=credential.key_fingerprint,
        message=services.MSG_REPLACED,
    )


@router.post("/validar", response_model=ValidationResponse)
def validate_key(
    user_id: int | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ValidationResponse:
    user = services.require_approved(user)
    services.reject_foreign_user(user_id, user)
    credential = services.get_credential(db, user.id)
    if credential is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=services.MSG_NO_KEY
        )
    previous_status = credential.status
    previous_last_validated_at = credential.last_validated_at
    try:
        plain = services.decrypt_key(credential.encrypted_key)
    except services.ProviderError:
        result = "error_comunicacion"
    else:
        result = services.validate_key_with_provider(plain)

    services.record_validation(db, credential.id, result)

    if result == "error_comunicacion":
        credential.status = previous_status
        credential.last_validated_at = previous_last_validated_at
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=services.MSG_PROVIDER_ERROR,
        )

    credential.status = "activa" if result == "valida" else "invalida"
    credential.last_validated_at = utcnow()
    credential.updated_at = utcnow()
    db.commit()
    services.audit_log("validate_key", user.id, "deepseek_credential", credential.id)
    message = (
        services.MSG_VALIDATION_OK
        if result == "valida"
        else services.MSG_VALIDATION_INVALID
    )
    return ValidationResponse(status=credential.status, message=message)


@router.delete("/clave", status_code=status.HTTP_204_NO_CONTENT)
def revoke_key(
    user_id: int | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Response:
    user = services.require_approved(user)
    services.reject_foreign_user(user_id, user)
    credential = services.get_credential(db, user.id)
    if credential is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=services.MSG_NO_KEY
        )
    credential_id = credential.id
    db.delete(credential)
    db.commit()
    services.audit_log("revoke_key", user.id, "deepseek_credential", credential_id)
    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
        headers={"X-Revocation-Message": services.MSG_REVOKED},
    )


@router.get("/consumo", response_model=ConsumptionResponse)
def get_consumption(
    user_id: int | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ConsumptionResponse:
    user = services.require_approved(user)
    services.reject_foreign_user(user_id, user)
    credential = services.get_credential(db, user.id)
    if credential is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=services.MSG_CONSUMPTION_NO_KEY,
        )
    try:
        plain = services.decrypt_key(credential.encrypted_key)
        consumption = services.fetch_consumption(plain)
    except services.ProviderError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=services.MSG_CONSUMPTION_ERROR,
        ) from None
    services.save_consumption(db, user.id, consumption)
    db.commit()
    services.audit_log("get_consumption", user.id, "deepseek_credential", credential.id)
    tokens_used = int(consumption.get("tokens_used", 0) or 0)
    cost_usd = float(consumption.get("cost_usd", 0.0) or 0.0)
    message = (
        services.MSG_CONSUMPTION_EMPTY
        if tokens_used == 0 and cost_usd == 0.0
        else None
    )
    return ConsumptionResponse(
        tokens_used=tokens_used,
        cost_usd=cost_usd,
        period=str(consumption.get("period") or utcnow().strftime("%Y-%m")),
        key_fingerprint=credential.key_fingerprint,
        message=message,
    )
