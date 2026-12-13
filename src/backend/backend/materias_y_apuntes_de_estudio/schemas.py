"""Esquemas Pydantic del módulo de materias y apuntes de estudio."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def _strip(value):
    if isinstance(value, str):
        return value.strip()
    return value


SubjectName = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=255)
]
NoteTitle = Annotated[str, BeforeValidator(_strip), Field(min_length=1, max_length=255)]
NoteContent = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=20000)
]


class SubjectCreate(BaseModel):
    name: SubjectName


class SubjectUpdate(BaseModel):
    name: SubjectName


class SubjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_user_id: int
    name: str
    created_at: datetime
    updated_at: datetime


class NoteCreate(BaseModel):
    title: NoteTitle
    content: NoteContent
    note_date: date


class NoteUpdate(BaseModel):
    title: NoteTitle
    content: NoteContent
    note_date: date


class NoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_id: int
    owner_user_id: int
    title: str
    content: str
    note_date: date
    created_at: datetime
    updated_at: datetime


class NoteListResponse(BaseModel):
    items: list[NoteRead] = Field(default_factory=list)
    total: int = 0
    message: str | None = None


class SubjectNotesCount(BaseModel):
    count: int
    warning: str | None = None
