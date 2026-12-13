"""Lógica de negocio compartida del módulo de materias y apuntes."""

from __future__ import annotations

import logging

import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    status_forbidden_message,
)

from .models import Note, Subject

logger = logging.getLogger("materias_y_apuntes_de_estudio")

MSG_NAME_REQUIRED = "El nombre de la materia es obligatorio"
MSG_SUBJECT_DUPLICATE = "Ya existe una materia con esa denominación"
MSG_SUBJECT_NOT_FOUND = "La materia no fue encontrada"
MSG_NOTE_NOT_FOUND = "El apunte no fue encontrado"
MSG_SUBJECT_FORBIDDEN = "No tienes acceso a esta materia"
MSG_NOTE_FORBIDDEN = "No tienes acceso a este apunte"
MSG_NO_RESULTS = "No se encontraron apuntes con los criterios indicados"


def notes_deletion_warning(count: int) -> str:
    """Devuelve la advertencia de borrado de apuntes asociados."""

    return (
        f"Esta materia contiene {count} apunte(s) que también se retirarán "
        "al eliminarla."
    )


def require_approved(user: User) -> User:
    """Exige que la cuenta esté aprobada para operar sobre su contenido."""

    if user.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=status_forbidden_message(user),
        )
    return user


def get_owned_subject(db: OrmSession, user: User, subject_id: int) -> Subject:
    """Devuelve una materia propia activa verificando propiedad antes de existencia."""

    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=MSG_SUBJECT_NOT_FOUND
        )
    if subject.owner_user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=MSG_SUBJECT_FORBIDDEN
        )
    if subject.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=MSG_SUBJECT_NOT_FOUND
        )
    return subject


def get_owned_note(db: OrmSession, user: User, note_id: int) -> Note:
    """Devuelve un apunte propio activo verificando propiedad antes de existencia."""

    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=MSG_NOTE_NOT_FOUND
        )
    if note.owner_user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=MSG_NOTE_FORBIDDEN
        )
    if note.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=MSG_NOTE_NOT_FOUND
        )
    return note


def subject_name_taken(
    db: OrmSession, owner_user_id: int, name: str, exclude_id: int | None = None
) -> bool:
    """Indica si el estudiante ya tiene una materia con ese nombre."""

    stmt = sa.select(Subject.id).where(
        Subject.owner_user_id == owner_user_id,
        sa.func.lower(Subject.name) == name.strip().lower(),
    )
    if exclude_id is not None:
        stmt = stmt.where(Subject.id != exclude_id)
    return db.execute(stmt.limit(1)).first() is not None


def audit_log(action: str, user_id: int, entity: str, entity_id: int) -> None:
    """Registra un evento de auditoría del contenido académico."""

    logger.info(
        "audit action=%s user_id=%s entity=%s entity_id=%s",
        action,
        user_id,
        entity,
        entity_id,
    )
