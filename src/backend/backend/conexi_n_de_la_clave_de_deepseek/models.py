"""Modelos de credenciales, validaciones y consumo de DeepSeek."""

from __future__ import annotations

from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


def utcnow() -> datetime:
    """Devuelve la fecha y hora actual en UTC."""

    return datetime.now(UTC)


class DeepSeekCredential(Base):
    """Clave de DeepSeek registrada por un estudiante aprobado."""

    __tablename__ = "deepseek_credentials"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id",
            ondelete="CASCADE",
            name="fk_deepseek_credentials_user_id_users",
        ),
        unique=True,
        nullable=False,
        index=True,
    )
    encrypted_key: Mapped[str] = mapped_column(sa.Text, nullable=False)
    key_fingerprint: Mapped[str] = mapped_column(sa.String(8), nullable=False)
    status: Mapped[str] = mapped_column(
        sa.String(24), nullable=False, default="pendiente_validacion"
    )
    last_validated_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )


class DeepSeekValidationLog(Base):
    """Resultado auditado de cada intento de validación de una clave."""

    __tablename__ = "deepseek_validation_logs"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    credential_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "deepseek_credentials.id",
            ondelete="CASCADE",
            name="fk_deepseek_validation_logs_credential_id_credentials",
        ),
        nullable=False,
        index=True,
    )
    result: Mapped[str] = mapped_column(sa.String(24), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )


class DeepSeekConsumption(Base):
    """Consumo registrado del proveedor para la clave de un estudiante."""

    __tablename__ = "deepseek_consumption"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    owner_user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id",
            ondelete="CASCADE",
            name="fk_deepseek_consumption_owner_user_id_users",
        ),
        nullable=False,
        index=True,
    )
    tokens_used: Mapped[int] = mapped_column(
        sa.Integer, nullable=False, default=0
    )
    cost_usd: Mapped[float] = mapped_column(
        sa.Numeric(12, 6), nullable=False, default=0
    )
    period: Mapped[str] = mapped_column(sa.String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
