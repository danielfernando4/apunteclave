"""Modelos SQLAlchemy de materias y apuntes de estudio."""

from __future__ import annotations

from datetime import UTC, date, datetime

import sqlalchemy as sa
from sqlalchemy import event
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.database import Base


def utcnow() -> datetime:
    """Devuelve la fecha y hora actual en UTC."""

    return datetime.now(UTC)


class Subject(Base):
    """Materia propia de un estudiante, agrupa sus apuntes."""

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    owner_user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id", ondelete="CASCADE", name="fk_subjects_owner_user_id_users"
        ),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True, index=True
    )

    notes: Mapped[list[Note]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )

    __table_args__ = (
        sa.UniqueConstraint(
            "owner_user_id", "name", name="uq_subjects_owner_user_id_name"
        ),
        sa.Index("ix_subjects_owner_active", "owner_user_id", "deleted_at"),
    )


class Note(Base):
    """Apunte de estudio asociado a una materia propia."""

    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "subjects.id", ondelete="CASCADE", name="fk_notes_subject_id_subjects"
        ),
        nullable=False,
        index=True,
    )
    owner_user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id", ondelete="CASCADE", name="fk_notes_owner_user_id_users"
        ),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    content: Mapped[str] = mapped_column(sa.Text, nullable=False)
    note_date: Mapped[date] = mapped_column(sa.Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True, index=True
    )

    subject: Mapped[Subject] = relationship(back_populates="notes")

    __table_args__ = (
        sa.Index(
            "ix_notes_owner_subject", "owner_user_id", "subject_id", "deleted_at"
        ),
    )


@event.listens_for(OrmSession, "before_flush")
def _cascade_account_deletion(
    session: OrmSession, _flush_context, _instances
) -> None:
    """Retira materias y apuntes cuando la cuenta pasa a estado eliminada."""

    now = utcnow()
    for obj in list(session.dirty):
        if not isinstance(obj, User) or obj.status != "deleted":
            continue
        history = sa.inspect(obj).attrs.status.history
        if not history.has_changes() or "deleted" not in (history.added or ()):
            continue
        session.execute(
            sa.update(Subject)
            .where(Subject.owner_user_id == obj.id, Subject.deleted_at.is_(None))
            .values(deleted_at=now)
        )
        session.execute(
            sa.update(Note)
            .where(Note.owner_user_id == obj.id, Note.deleted_at.is_(None))
            .values(deleted_at=now)
        )
