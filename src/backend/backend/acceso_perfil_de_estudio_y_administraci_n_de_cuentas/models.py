"""Modelos de identidad, sesiones, perfiles y auditoría."""

from __future__ import annotations

from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


def utcnow() -> datetime:
    """Devuelve la fecha y hora actual en UTC."""

    return datetime.now(UTC)


class User(Base):
    """Cuenta de usuario (administrador inicial o estudiante)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        sa.String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        sa.String(20), nullable=False, default="student"
    )
    status: Mapped[str] = mapped_column(
        sa.String(20), nullable=False, default="pending"
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    last_login_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )

    profile: Mapped[UserProfile | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    sessions: Mapped[list[Session]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    status_history: Mapped[list[AccountStatusHistory]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    study_space: Mapped[StudySpace | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        sa.Index(
            "uq_users_single_admin",
            "role",
            unique=True,
            sqlite_where=sa.text("role = 'admin'"),
            postgresql_where=sa.text("role = 'admin'"),
        ),
    )


class Session(Base):
    """Sesión de autenticación respaldada por un token hasheado."""

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    token_hash: Mapped[str] = mapped_column(
        sa.String(128), unique=True, nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey("users.id", ondelete="CASCADE", name="fk_sessions_user_id_users"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    expires_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )

    user: Mapped[User] = relationship(back_populates="sessions")


class UserProfile(Base):
    """Perfil de estudio de un usuario."""

    __tablename__ = "user_profiles"

    user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id", ondelete="CASCADE", name="fk_user_profiles_user_id_users"
        ),
        primary_key=True,
        nullable=False,
    )
    full_name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    education_level: Mapped[str] = mapped_column(sa.String(120), nullable=False)
    subjects: Mapped[list] = mapped_column(sa.JSON, nullable=False, default=list)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    user: Mapped[User] = relationship(back_populates="profile")


class AccountStatusHistory(Base):
    """Historial de cambios de estado de una cuenta."""

    __tablename__ = "account_status_history"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id",
            ondelete="CASCADE",
            name="fk_account_status_history_user_id_users",
        ),
        nullable=False,
        index=True,
    )
    previous_status: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    new_status: Mapped[str] = mapped_column(sa.String(20), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )

    user: Mapped[User] = relationship(back_populates="status_history")


class StudySpace(Base):
    """Espacio personal de estudio de un usuario."""

    __tablename__ = "study_spaces"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id", ondelete="CASCADE", name="fk_study_spaces_user_id_users"
        ),
        unique=True,
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )

    user: Mapped[User] = relationship(back_populates="study_space")
    items: Mapped[list[StudySpaceItem]] = relationship(
        back_populates="study_space", cascade="all, delete-orphan"
    )


class StudySpaceItem(Base):
    """Elemento de contenido dentro de un espacio de estudio."""

    __tablename__ = "study_space_items"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    study_space_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "study_spaces.id",
            ondelete="CASCADE",
            name="fk_study_space_items_study_space_id_study_spaces",
        ),
        nullable=False,
        index=True,
    )
    owner_user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id",
            ondelete="CASCADE",
            name="fk_study_space_items_owner_user_id_users",
        ),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )

    study_space: Mapped[StudySpace] = relationship(back_populates="items")
