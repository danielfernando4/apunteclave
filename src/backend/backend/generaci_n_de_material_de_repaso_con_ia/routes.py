"""Rutas HTTP del módulo de generación de material de repaso con IA."""

from __future__ import annotations

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    get_current_user,
)
from backend.database import get_db
from backend.materias_y_apuntes_de_estudio.models import Note

from . import services
from .models import ReviewMaterial, ReviewMaterialAnswer, utcnow
from .schemas import (
    AnswerOut,
    AnswerRequest,
    AvailableNoteOut,
    CardsRequest,
    GenerateRequest,
    MaterialOut,
    SaveMaterialRequest,
)

router = APIRouter()


@router.get("/apuntes-disponibles", response_model=list[AvailableNoteOut])
def list_available_notes(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[AvailableNoteOut]:
    services.require_approved(user)
    notes = list(
        db.execute(
            sa.select(Note)
            .where(Note.owner_user_id == user.id, Note.deleted_at.is_(None))
            .order_by(Note.subject_id.asc(), Note.note_date.desc(), Note.id.desc())
        )
        .scalars()
        .all()
    )
    return [
        AvailableNoteOut(
            id=note.id,
            subject_id=note.subject_id,
            title=note.title,
            content_length=len(note.content or ""),
        )
        for note in notes
    ]


@router.post(
    "/generar", status_code=status.HTTP_201_CREATED, response_model=MaterialOut
)
def generate_material(
    payload: GenerateRequest,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    return services.generate(db, user, payload.kind, payload.note_ids)


@router.post(
    "/tarjetas", status_code=status.HTTP_201_CREATED, response_model=MaterialOut
)
def generate_cards(
    payload: CardsRequest,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    return services.generate(db, user, "tarjetas", payload.note_ids)


@router.get("/tarjetas", response_model=list[MaterialOut])
def list_cards(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[ReviewMaterial]:
    services.require_approved(user)
    return services.list_owned(db, user.id, kind="tarjetas")


@router.get("/materiales", response_model=list[MaterialOut])
def list_materials(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[ReviewMaterial]:
    services.require_approved(user)
    return services.list_owned(db, user.id)


@router.get("/materiales/{material_id}", response_model=MaterialOut)
def get_material(
    material_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    return services.get_owned_material(db, user, material_id)


@router.post(
    "/materiales", status_code=status.HTTP_201_CREATED, response_model=MaterialOut
)
def save_reviewed_material(
    payload: SaveMaterialRequest,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    material = services.get_owned_material(db, user, payload.material_id)
    if material.status == "guardado":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=services.MSG_ALREADY_SAVED,
        )
    if payload.source_note_ids:
        notes = services.resolve_notes(db, user, payload.source_note_ids)
        material.source_note_ids = [note.id for note in notes]
    if payload.subject_id is not None:
        services.resolve_subject(db, user, payload.subject_id)
        material.subject_id = payload.subject_id
    material.status = "guardado"
    material.saved_at = utcnow()
    material.updated_at = utcnow()
    db.commit()
    db.refresh(material)
    services.audit_log(
        "save", user.id, "review_material", material.id, material.kind
    )
    return material


@router.delete("/materiales/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_material(
    material_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Response:
    services.require_approved(user)
    services.delete_material(db, user, material_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/materiales/{material_id}/respuestas",
    status_code=status.HTTP_201_CREATED,
    response_model=list[AnswerOut],
)
def submit_answers(
    material_id: int,
    payload: list[AnswerRequest],
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[ReviewMaterialAnswer]:
    services.require_approved(user)
    material = services.get_owned_material(db, user, material_id)
    if material.kind != "cuestionario":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=services.MSG_ANSWERS_ONLY_QUESTIONNAIRE,
        )
    answers = [
        ReviewMaterialAnswer(
            material_id=material_id,
            question_index=item.question_index,
            answer_text=item.answer_text,
        )
        for item in payload
    ]
    db.add_all(answers)
    db.commit()
    for answer in answers:
        db.refresh(answer)
    services.audit_log(
        "answer", user.id, "review_material", material_id, "cuestionario"
    )
    return answers


@router.get("/material/{material_id}", response_model=MaterialOut)
def get_material_review(
    material_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    return services.get_owned_material(db, user, material_id)


@router.delete("/material/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def discard_material(
    material_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> Response:
    services.require_approved(user)
    services.discard_material(db, user, material_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/material/{material_id}/guardar", response_model=MaterialOut)
def save_material(
    material_id: int,
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> ReviewMaterial:
    services.require_approved(user)
    return services.save_material(db, user, material_id)


@router.get("/material", response_model=list[MaterialOut])
def list_saved_materials(
    user: User = Depends(get_current_user),
    db: OrmSession = Depends(get_db),
) -> list[ReviewMaterial]:
    services.require_approved(user)
    return services.list_owned(db, user.id, saved_only=True)
