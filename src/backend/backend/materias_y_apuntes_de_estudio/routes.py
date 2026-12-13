"""Rutas HTTP del módulo de materias y apuntes de estudio."""

from __future__ import annotations

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    get_current_user,
)
from backend.database import get_db

from . import services
from .models import Note, Subject, utcnow
from .schemas import (
    NoteCreate,
    NoteListResponse,
    NoteRead,
    NoteUpdate,
    SubjectCreate,
    SubjectNotesCount,
    SubjectRead,
    SubjectUpdate,
)

router = APIRouter()


def _active_notes_count(db: OrmSession, subject_id: int) -> int:
    """Cuenta los apuntes activos de una materia."""

    total = db.execute(
        sa.select(sa.func.count(Note.id)).where(
            Note.subject_id == subject_id, Note.deleted_at.is_(None)
        )
    ).scalar_one()
    return int(total)


@router.post(
    "/materias", status_code=status.HTTP_201_CREATED, response_model=SubjectRead
)
def create_subject(
    payload: SubjectCreate,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Subject:
    user = services.require_approved(user)
    if services.subject_name_taken(db, user.id, payload.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_SUBJECT_DUPLICATE
        )
    subject = Subject(owner_user_id=user.id, name=payload.name)
    db.add(subject)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_SUBJECT_DUPLICATE
        ) from None
    db.refresh(subject)
    services.audit_log("create", user.id, "subject", subject.id)
    return subject


@router.get("/materias", response_model=list[SubjectRead])
def list_subjects(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[Subject]:
    user = services.require_approved(user)
    return list(
        db.execute(
            sa.select(Subject)
            .where(Subject.owner_user_id == user.id, Subject.deleted_at.is_(None))
            .order_by(Subject.created_at.asc(), Subject.id.asc())
        )
        .scalars()
        .all()
    )


@router.get("/materias/{materia_id}", response_model=SubjectRead)
def get_subject(
    materia_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Subject:
    user = services.require_approved(user)
    return services.get_owned_subject(db, user, materia_id)


@router.patch("/materias/{materia_id}", response_model=SubjectRead)
def rename_subject(
    materia_id: int,
    payload: SubjectUpdate,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Subject:
    user = services.require_approved(user)
    subject = services.get_owned_subject(db, user, materia_id)
    if services.subject_name_taken(db, user.id, payload.name, exclude_id=subject.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_SUBJECT_DUPLICATE
        )
    subject.name = payload.name
    subject.updated_at = utcnow()
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=services.MSG_SUBJECT_DUPLICATE
        ) from None
    db.refresh(subject)
    services.audit_log("update", user.id, "subject", subject.id)
    return subject


@router.delete("/materias/{materia_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    materia_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Response:
    user = services.require_approved(user)
    subject = services.get_owned_subject(db, user, materia_id)
    notes_count = _active_notes_count(db, subject.id)
    now = utcnow()
    db.execute(
        sa.update(Note)
        .where(Note.subject_id == subject.id, Note.deleted_at.is_(None))
        .values(deleted_at=now)
    )
    subject.deleted_at = now
    subject.updated_at = now
    db.commit()
    services.audit_log("delete", user.id, "subject", subject.id)
    headers = {"X-Apuntes-Eliminados": str(notes_count)}
    if notes_count > 0:
        headers["Warning"] = (
            "La eliminacion de la materia retirara los apuntes asociados"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=headers)


@router.get(
    "/materias/{materia_id}/apuntes/count", response_model=SubjectNotesCount
)
def count_subject_notes(
    materia_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> SubjectNotesCount:
    user = services.require_approved(user)
    subject = services.get_owned_subject(db, user, materia_id)
    total = _active_notes_count(db, subject.id)
    warning = services.notes_deletion_warning(total) if total > 0 else None
    return SubjectNotesCount(count=total, warning=warning)


@router.post(
    "/materias/{materia_id}/apuntes",
    status_code=status.HTTP_201_CREATED,
    response_model=NoteRead,
)
def create_note(
    materia_id: int,
    payload: NoteCreate,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Note:
    user = services.require_approved(user)
    subject = services.get_owned_subject(db, user, materia_id)
    note = Note(
        subject_id=subject.id,
        owner_user_id=user.id,
        title=payload.title,
        content=payload.content,
        note_date=payload.note_date,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    services.audit_log("create", user.id, "note", note.id)
    return note


@router.get("/materias/{materia_id}/apuntes", response_model=list[NoteRead])
def list_subject_notes(
    materia_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[Note]:
    user = services.require_approved(user)
    subject = services.get_owned_subject(db, user, materia_id)
    return list(
        db.execute(
            sa.select(Note)
            .where(Note.subject_id == subject.id, Note.deleted_at.is_(None))
            .order_by(Note.note_date.desc(), Note.id.desc())
        )
        .scalars()
        .all()
    )


@router.get("/apuntes", response_model=NoteListResponse)
def search_notes(
    q: str | None = Query(default=None),
    materia_id: int | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> NoteListResponse:
    user = services.require_approved(user)
    subject_id: int | None = None
    if materia_id is not None:
        subject_id = services.get_owned_subject(db, user, materia_id).id

    stmt = sa.select(Note).where(
        Note.owner_user_id == user.id, Note.deleted_at.is_(None)
    )
    if subject_id is not None:
        stmt = stmt.where(Note.subject_id == subject_id)
    keyword = (q or "").strip().lower()
    if keyword:
        pattern = f"%{keyword}%"
        stmt = stmt.where(
            sa.or_(
                sa.func.lower(Note.title).like(pattern),
                sa.func.lower(Note.content).like(pattern),
            )
        )
    notes = list(
        db.execute(stmt.order_by(Note.note_date.desc(), Note.id.desc()))
        .scalars()
        .all()
    )
    message = services.MSG_NO_RESULTS if not notes else None
    return NoteListResponse(items=notes, total=len(notes), message=message)


@router.get("/apuntes/{apunte_id}", response_model=NoteRead)
def get_note(
    apunte_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Note:
    user = services.require_approved(user)
    return services.get_owned_note(db, user, apunte_id)


@router.put("/apuntes/{apunte_id}", response_model=NoteRead)
def update_note(
    apunte_id: int,
    payload: NoteUpdate,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Note:
    user = services.require_approved(user)
    note = services.get_owned_note(db, user, apunte_id)
    note.title = payload.title
    note.content = payload.content
    note.note_date = payload.note_date
    note.updated_at = utcnow()
    db.commit()
    db.refresh(note)
    services.audit_log("update", user.id, "note", note.id)
    return note


@router.delete("/apuntes/{apunte_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    apunte_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Response:
    user = services.require_approved(user)
    note = services.get_owned_note(db, user, apunte_id)
    note.deleted_at = utcnow()
    note.updated_at = utcnow()
    db.commit()
    services.audit_log("delete", user.id, "note", note.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
