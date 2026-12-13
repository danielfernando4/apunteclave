"""Modelos SQLAlchemy del material de repaso generado con IA."""

from __future__ import annotations

from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


def utcnow() -> datetime:
    """Devuelve la fecha y hora actual en UTC."""

    return datetime.now(UTC)


class ReviewMaterial(Base):
    """Material de repaso generado por un estudiante."""

    __tablename__ = "review_materials"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    owner_user_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "users.id",
            ondelete="CASCADE",
            name="fk_review_materials_owner_user_id_users",
        ),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "subjects.id",
            ondelete="CASCADE",
            name="fk_review_materials_subject_id_subjects",
        ),
        nullable=False,
        index=True,
    )
    kind: Mapped[str] = mapped_column(sa.String(24), nullable=False)
    status: Mapped[str] = mapped_column(
        sa.String(24), nullable=False, default="en_revision"
    )
    payload: Mapped[dict] = mapped_column(sa.JSON, nullable=False, default=dict)
    source_note_ids: Mapped[list] = mapped_column(
        sa.JSON, nullable=False, default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )
    saved_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True), nullable=True, index=True
    )

    sources: Mapped[list[ReviewMaterialSource]] = relationship(
        back_populates="material", cascade="all, delete-orphan"
    )
    answers: Mapped[list[ReviewMaterialAnswer]] = relationship(
        back_populates="material", cascade="all, delete-orphan"
    )

    __table_args__ = (
        sa.Index(
            "ix_review_materials_owner_status", "owner_user_id", "status"
        ),
        sa.Index(
            "ix_review_materials_owner_kind", "owner_user_id", "kind"
        ),
    )


class ReviewMaterialSource(Base):
    """Apunte de origen vinculado a un material de repaso."""

    __tablename__ = "review_material_sources"

    material_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "review_materials.id",
            ondelete="CASCADE",
            name="fk_review_material_sources_material_id_materials",
        ),
        primary_key=True,
    )
    note_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "notes.id",
            ondelete="CASCADE",
            name="fk_review_material_sources_note_id_notes",
        ),
        primary_key=True,
    )

    material: Mapped[ReviewMaterial] = relationship(back_populates="sources")


class ReviewMaterialAnswer(Base):
    """Respuesta de autoevaluación registrada sin calificación automática."""

    __tablename__ = "review_material_answers"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(
        sa.Integer,
        sa.ForeignKey(
            "review_materials.id",
            ondelete="CASCADE",
            name="fk_review_material_answers_material_id_materials",
        ),
        nullable=False,
        index=True,
    )
    question_index: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    answer_text: Mapped[str] = mapped_column(sa.Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow
    )

    material: Mapped[ReviewMaterial] = relationship(back_populates="answers")
