"""Esquemas Pydantic del módulo de generación de material de repaso."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

MaterialKind = Literal["guia", "conceptos", "cuestionario", "tarjetas"]
MaterialStatus = Literal["en_revision", "guardado"]


def _strip(value):
    if isinstance(value, str):
        return value.strip()
    return value


AnswerText = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=5000)
]


class GenerateRequest(BaseModel):
    """Solicitud de generación de material de repaso."""

    note_ids: list[int] = Field(min_length=1)
    kind: MaterialKind


class CardsRequest(BaseModel):
    """Solicitud de generación de tarjetas de repaso."""

    note_ids: list[int] = Field(min_length=1)


class SaveMaterialRequest(BaseModel):
    """Solicitud para guardar material revisado."""

    material_id: int
    subject_id: int | None = None
    source_note_ids: list[int] | None = None


class AnswerRequest(BaseModel):
    """Respuesta individual de un cuestionario, sin calificación."""

    question_index: int = Field(ge=0)
    answer_text: AnswerText


class AnswerOut(BaseModel):
    """Respuesta registrada de un cuestionario."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    material_id: int
    question_index: int
    answer_text: str
    created_at: datetime


class MaterialOut(BaseModel):
    """Material de repaso generado, sin datos sensibles."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_user_id: int
    subject_id: int
    kind: MaterialKind
    status: MaterialStatus
    payload: dict
    source_note_ids: list[int] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    saved_at: datetime | None = None


class MaterialListOut(BaseModel):
    """Envoltura de listado de material propio."""

    items: list[MaterialOut] = Field(default_factory=list)
    total: int = 0


class AvailableNoteOut(BaseModel):
    """Apunte propio disponible como fuente de texto."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_id: int
    title: str
    content_length: int
