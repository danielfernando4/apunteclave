"""Lógica de negocio y cliente DeepSeek del material de repaso."""

from __future__ import annotations

import logging
from datetime import datetime

import httpx
import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    status_forbidden_message,
)
from backend.conexi_n_de_la_clave_de_deepseek import services as deepseek_services
from backend.materias_y_apuntes_de_estudio.models import Note, Subject

from . import sanitize_error_message
from .models import ReviewMaterial, ReviewMaterialSource, utcnow

logger = logging.getLogger("generaci_n_de_material_de_repaso_con_ia")

MIN_TEXT_LENGTH = 200

MSG_NO_NOTES = "Debe seleccionar al menos un apunte para generar material de repaso."
MSG_NOTE_NOT_FOUND = "El apunte no fue encontrado"
MSG_NOTE_FORBIDDEN = "No tienes acceso a este apunte"
MSG_INSUFFICIENT_TEXT = (
    "El contenido de los apuntes es insuficiente. "
    "Selecciona apuntes con más contenido."
)
MSG_NO_KEY = (
    "No hay una clave de DeepSeek configurada. Regístrala en tu perfil."
)
MSG_KEY_INVALID = (
    "La clave de DeepSeek no es aceptada por el proveedor. "
    "Reemplázala o valídala nuevamente."
)
MSG_PROVIDER_FAILURE = "No se pudo completar la generación. Reintenta más tarde."
MSG_MATERIAL_NOT_FOUND = "El material de repaso no fue encontrado"
MSG_MATERIAL_FORBIDDEN = "No tienes acceso a este material de repaso"
MSG_ALREADY_SAVED = "El material de repaso ya se encuentra guardado"
MSG_SUBJECT_NOT_FOUND = "La materia no fue encontrada"
MSG_SUBJECT_FORBIDDEN = "No tienes acceso a esta materia"
MSG_DISCARD_ONLY_REVIEW = (
    "Solo puedes descartar material que se encuentre en revisión."
)
MSG_ANSWERS_ONLY_QUESTIONNAIRE = (
    "Solo puedes responder preguntas de un cuestionario."
)


class ProviderRejected(Exception):
    """El proveedor rechazó la clave configurada."""


def require_approved(user: User) -> User:
    """Exige una cuenta aprobada para operar sobre material de repaso."""

    if user.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=status_forbidden_message(user),
        )
    return user


def resolve_notes(
    db: OrmSession, user: User, note_ids: list[int]
) -> list[Note]:
    """Valida pertenencia y existencia de los apuntes seleccionados."""

    if not note_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=MSG_NO_NOTES
        )
    notes: list[Note] = []
    seen: set[int] = set()
    for note_id in note_ids:
        if note_id in seen:
            continue
        seen.add(note_id)
        note = db.get(Note, note_id)
        if note is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=MSG_NOTE_NOT_FOUND,
            )
        if note.owner_user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=MSG_NOTE_FORBIDDEN,
            )
        if note.deleted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=MSG_NOTE_NOT_FOUND,
            )
        notes.append(note)
    if not notes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=MSG_NO_NOTES
        )
    return notes


def resolve_subject(db: OrmSession, user: User, subject_id: int) -> Subject:
    """Valida que la materia exista y pertenezca al estudiante autenticado."""

    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=MSG_SUBJECT_NOT_FOUND,
        )
    if subject.owner_user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=MSG_SUBJECT_FORBIDDEN,
        )
    if subject.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=MSG_SUBJECT_NOT_FOUND,
        )
    return subject


def aggregate_text(notes: list[Note]) -> str:
    """Une el contenido de los apuntes y exige un mínimo de texto."""

    text = "\n\n".join(note.content or "" for note in notes).strip()
    if len(text) < MIN_TEXT_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=MSG_INSUFFICIENT_TEXT,
        )
    return text


def load_credential(db: OrmSession, user: User) -> str:
    """Descifra la clave vigente del estudiante sin exponerla."""

    credential = deepseek_services.get_credential(db, user.id)
    if credential is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_NO_KEY
        )
    if credential.status == "invalida":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=MSG_KEY_INVALID
        )
    try:
        return deepseek_services.decrypt_key(credential.encrypted_key)
    except deepseek_services.ProviderError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=MSG_KEY_INVALID
        ) from None


def _stub_payload(kind: str, text: str) -> dict:
    """Material de demostración determinista para claves de entorno de pruebas."""

    snippet = " ".join(text.split())[:280]
    if kind == "conceptos":
        return {
            "concepts": [
                {"term": "Concepto principal", "definition": snippet},
                {
                    "term": "Ideas clave",
                    "definition": "Resumen de los puntos esenciales de los apuntes.",
                },
            ]
        }
    if kind == "cuestionario":
        return {
            "questions": [
                {
                    "question": "¿Cuál es la idea central de los apuntes?",
                    "options": [
                        "La idea descrita en el contenido",
                        "Una idea sin relación",
                        "Ninguna de las anteriores",
                    ],
                },
                {
                    "question": "¿Qué concepto se repite en el material?",
                    "options": list({"Uno", "Dos", "Tres"}),
                },
            ]
        }
    if kind == "tarjetas":
        return {
            "cards": [
                {"front": "¿De qué tratan los apuntes?", "back": snippet},
                {
                    "front": "Idea clave",
                    "back": "Repasa los conceptos principales del material.",
                },
            ]
        }
    return {
        "title": "Guía de estudio",
        "sections": [
            {"heading": "Contenido principal", "body": snippet},
            {
                "heading": "Puntos clave",
                "body": "Revisa y refuerza los conceptos centrales de tus apuntes.",
            },
        ],
    }


class DeepSeekClient:
    """Cliente HTTP mínimo para el proveedor DeepSeek."""

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    def generate(self, kind: str, text: str, api_key: str) -> dict:
        """Genera el material solicitado a partir del texto de los apuntes."""

        key = (api_key or "").strip()
        if deepseek_services.is_stub_key(key):
            return _stub_payload(kind, text)

        prompt = (
            "Genera material de repaso académico en español del tipo "
            f"'{kind}' a partir de los siguientes apuntes:\n\n{text[:12000]}"
        )
        response = httpx.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Eres un asistente de estudio. Responde únicamente "
                            "con JSON válido."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=self.timeout,
        )
        if response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
        ):
            raise ProviderRejected(MSG_KEY_INVALID)
        response.raise_for_status()
        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            import json

            return json.loads(content)
        except (ValueError, KeyError, TypeError) as exc:
            raise httpx.HTTPError("Respuesta inválida del proveedor") from exc


def get_owned_material(
    db: OrmSession, user: User, material_id: int
) -> ReviewMaterial:
    """Devuelve material propio verificando propiedad antes que existencia."""

    material = db.get(ReviewMaterial, material_id)
    if material is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=MSG_MATERIAL_NOT_FOUND,
        )
    if material.owner_user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=MSG_MATERIAL_FORBIDDEN,
        )
    if material.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=MSG_MATERIAL_NOT_FOUND,
        )
    return material


def generate(
    db: OrmSession,
    user: User,
    kind: str,
    note_ids: list[int],
    client: DeepSeekClient | None = None,
) -> ReviewMaterial:
    """Genera y persiste material de repaso en revisión."""

    notes = resolve_notes(db, user, note_ids)
    text = aggregate_text(notes)
    api_key = load_credential(db, user)
    generator = client or DeepSeekClient()
    try:
        payload = generator.generate(kind, text, api_key)
    except ProviderRejected:
        audit_log("generate_rejected", user.id, "review_material", 0, kind)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=sanitize_error_message(MSG_KEY_INVALID, api_key),
        ) from None
    except (httpx.HTTPError, OSError, ValueError):
        audit_log("generate_failed", user.id, "review_material", 0, kind)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=sanitize_error_message(MSG_PROVIDER_FAILURE, api_key),
        ) from None

    material = ReviewMaterial(
        owner_user_id=user.id,
        subject_id=notes[0].subject_id,
        kind=kind,
        status="en_revision",
        payload=payload or {},
        source_note_ids=[note.id for note in notes],
    )
    db.add(material)
    db.flush()
    for note in notes:
        db.add(ReviewMaterialSource(material_id=material.id, note_id=note.id))
    db.commit()
    db.refresh(material)
    audit_log("generate", user.id, "review_material", material.id, kind)
    return material


def list_owned(
    db: OrmSession,
    user_id: int,
    *,
    kind: str | None = None,
    saved_only: bool = False,
) -> list[ReviewMaterial]:
    """Lista material propio activo, opcionalmente por tipo o guardado."""

    stmt = sa.select(ReviewMaterial).where(
        ReviewMaterial.owner_user_id == user_id,
        ReviewMaterial.deleted_at.is_(None),
    )
    if kind is not None:
        stmt = stmt.where(ReviewMaterial.kind == kind)
    if saved_only:
        stmt = stmt.where(ReviewMaterial.status == "guardado")
    stmt = stmt.order_by(
        ReviewMaterial.created_at.desc(), ReviewMaterial.id.desc()
    )
    return list(db.execute(stmt).scalars().all())


def save_material(db: OrmSession, user: User, material_id: int) -> ReviewMaterial:
    """Marca material propio como guardado, rechazando duplicados."""

    material = get_owned_material(db, user, material_id)
    if material.status == "guardado":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_ALREADY_SAVED
        )
    resolve_subject(db, user, material.subject_id)
    now: datetime = utcnow()
    material.status = "guardado"
    material.saved_at = now
    material.updated_at = now
    db.commit()
    db.refresh(material)
    audit_log("save", user.id, "review_material", material.id, material.kind)
    return material


def _soft_delete(
    db: OrmSession, user: User, material: ReviewMaterial, action: str
) -> None:
    """Aplica borrado lógico y registra la auditoría de la operación."""

    material.deleted_at = utcnow()
    material.updated_at = utcnow()
    db.commit()
    audit_log(action, user.id, "review_material", material.id, material.kind)


def discard_material(db: OrmSession, user: User, material_id: int) -> None:
    """Descarta material propio únicamente mientras está en revisión."""

    material = get_owned_material(db, user, material_id)
    if material.status != "en_revision":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=MSG_DISCARD_ONLY_REVIEW,
        )
    _soft_delete(db, user, material, "discard")


def delete_material(db: OrmSession, user: User, material_id: int) -> None:
    """Elimina material propio (guardado o en revisión) mediante borrado lógico."""

    material = get_owned_material(db, user, material_id)
    _soft_delete(db, user, material, "delete")


def audit_log(
    action: str,
    user_id: int,
    entity: str,
    entity_id: int,
    kind: str | None = None,
) -> None:
    """Registra auditoría sin incluir claves ni datos sensibles."""

    logger.info(
        "audit action=%s user_id=%s entity=%s entity_id=%s kind=%s",
        action,
        user_id,
        entity,
        entity_id,
        kind or "",
    )
