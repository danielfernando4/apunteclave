"""Esquemas Pydantic del módulo de conexión de la clave de DeepSeek."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, Field

ConnectionStatus = Literal["activa", "invalida", "pendiente_validacion", "no_configurada"]


def _strip(value):
    if isinstance(value, str):
        return value.strip()
    return value


ApiKeyStr = Annotated[str, BeforeValidator(_strip), Field(max_length=512)]


class KeyPayload(BaseModel):
    """Cuerpo para registrar o reemplazar una clave propia."""

    api_key: ApiKeyStr
    user_id: int | None = None


class KeyRegisteredResponse(BaseModel):
    status: ConnectionStatus
    key_fingerprint: str
    message: str


class ConnectionStatusResponse(BaseModel):
    status: ConnectionStatus
    key_fingerprint: str | None = None
    last_validated_at: datetime | None = None
    guidance: str
    configured: bool = False


class ValidationResponse(BaseModel):
    status: ConnectionStatus
    message: str


class ConsumptionResponse(BaseModel):
    tokens_used: int
    cost_usd: float
    period: str
    key_fingerprint: str
    message: str | None = None


class ConfiguredResponse(BaseModel):
    configured: bool
