"""Lógica de negocio del módulo de acceso y administración de cuentas."""

from __future__ import annotations

from datetime import UTC, datetime

import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as OrmSession

from .models import (
    AccountStatusHistory,
    StudySpace,
    StudySpaceItem,
    User,
    UserProfile,
    utcnow,
)
from .schemas import (
    AccountOut,
    ProfileOut,
    RegisterRequest,
    SetupRequest,
    SpaceOut,
    UserOut,
)
from .security import create_session, hash_password, verify_password

MSG_NO_ADMIN = "La configuración inicial no está completada"
MSG_SETUP_COMPLETED = "La configuración inicial ya fue completada"
MSG_INVALID_CREDENTIALS = "Credenciales no válidas"
MSG_PENDING = "La cuenta está pendiente de aprobación"
MSG_DISABLED = "La cuenta no está habilitada"
MSG_NOT_FOUND = "La cuenta no fue encontrada"
MSG_NOT_APPROVABLE = "La cuenta no es aprobable en su estado actual"
MSG_NOT_CANCELLABLE = "La cuenta no es cancelable en su estado actual"
MSG_ALREADY_DELETED = "La cuenta ya fue eliminada"
MSG_EMAIL_IN_USE = "El identificador ya está en uso"


def normalize_email(email: str) -> str:
    return email.strip().lower()


def admin_exists(db: OrmSession) -> bool:
    return (
        db.execute(select(User.id).where(User.role == "admin").limit(1)).first()
        is not None
    )


def get_user_by_email(db: OrmSession, email: str) -> User | None:
    normalized = normalize_email(email)
    return db.execute(
        select(User).where(sa.func.lower(User.email) == normalized)
    ).scalar_one_or_none()


def get_user_by_id(db: OrmSession, user_id: int) -> User | None:
    return db.get(User, user_id)


def ensure_study_space(db: OrmSession, user: User) -> StudySpace:
    space = db.execute(
        select(StudySpace).where(StudySpace.user_id == user.id)
    ).scalar_one_or_none()
    if space is None:
        space = StudySpace(user_id=user.id)
        db.add(space)
        db.flush()
    return space


def _create_profile(
    db: OrmSession, user: User, full_name: str, education_level: str, subjects: list[str]
) -> UserProfile:
    profile = UserProfile(
        user_id=user.id,
        full_name=full_name,
        education_level=education_level,
        subjects=list(subjects),
    )
    db.add(profile)
    db.flush()
    return profile


def create_admin_account(db: OrmSession, payload: SetupRequest) -> tuple[User, str]:
    """Crea el único administrador inicial y devuelve su token de sesión."""

    if admin_exists(db):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_SETUP_COMPLETED
        )
    if get_user_by_email(db, payload.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_EMAIL_IN_USE
        )
    user = User(
        email=normalize_email(payload.email),
        password_hash=hash_password(payload.password),
        role="admin",
        status="approved",
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_SETUP_COMPLETED
        ) from None
    _create_profile(db, user, payload.full_name, "Administrador", [])
    ensure_study_space(db, user)
    token = create_session(db, user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_SETUP_COMPLETED
        ) from None
    db.refresh(user)
    return user, token


def register_student(db: OrmSession, payload: RegisterRequest) -> User:
    """Registra un estudiante en estado pendiente."""

    if not admin_exists(db):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_NO_ADMIN
        )
    if get_user_by_email(db, payload.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_EMAIL_IN_USE
        )
    user = User(
        email=normalize_email(payload.email),
        password_hash=hash_password(payload.password),
        role="student",
        status="pending",
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_EMAIL_IN_USE
        ) from None
    _create_profile(
        db, user, payload.full_name, payload.education_level, payload.subjects
    )
    ensure_study_space(db, user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_EMAIL_IN_USE
        ) from None
    db.refresh(user)
    return user


def authenticate_user(db: OrmSession, email: str, password: str) -> User:
    """Valida credenciales y estado de la cuenta antes de conceder sesión."""

    if not admin_exists(db):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_NO_ADMIN
        )
    user = get_user_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MSG_INVALID_CREDENTIALS,
        )
    if user.status == "pending":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=MSG_PENDING)
    if user.status in {"cancelled", "deleted"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=MSG_DISABLED)
    if user.status != "approved":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=MSG_DISABLED)
    user.last_login_at = datetime.now(UTC)
    db.commit()
    db.refresh(user)
    return user


def record_status_change(
    db: OrmSession, user: User, previous_status: str, new_status: str
) -> None:
    db.add(
        AccountStatusHistory(
            user_id=user.id,
            previous_status=previous_status,
            new_status=new_status,
        )
    )


def get_account_or_404(db: OrmSession, account_id: int) -> User:
    user = db.get(User, account_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=MSG_NOT_FOUND
        )
    return user


def approve_account(db: OrmSession, user: User) -> User:
    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    if user.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_NOT_APPROVABLE
        )
    previous = user.status
    user.status = "approved"
    user.updated_at = utcnow()
    record_status_change(db, user, previous, "approved")
    ensure_study_space(db, user)
    db.commit()
    db.refresh(user)
    return user


def cancel_account(db: OrmSession, user: User) -> User:
    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    if user.status in {"cancelled", "deleted"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_NOT_CANCELLABLE
        )
    previous = user.status
    user.status = "cancelled"
    user.updated_at = utcnow()
    record_status_change(db, user, previous, "cancelled")
    db.commit()
    db.refresh(user)
    return user


def delete_account(db: OrmSession, user: User) -> User:
    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    if user.status == "deleted":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=MSG_ALREADY_DELETED
        )
    previous = user.status
    now = utcnow()
    user.status = "deleted"
    user.deleted_at = now
    user.updated_at = now
    record_status_change(db, user, previous, "deleted")
    db.execute(
        sa.update(StudySpaceItem)
        .where(
            StudySpaceItem.owner_user_id == user.id,
            StudySpaceItem.deleted_at.is_(None),
        )
        .values(deleted_at=now)
    )
    db.commit()
    db.refresh(user)
    return user


def serialize_user(user: User) -> UserOut:
    profile = user.profile
    return UserOut(
        id=user.id,
        email=user.email,
        role=user.role,
        status=user.status,
        full_name=profile.full_name if profile else None,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_login_at=user.last_login_at,
        deleted_at=user.deleted_at,
    )


def serialize_profile(profile: UserProfile) -> ProfileOut:
    return ProfileOut(
        user_id=profile.user_id,
        full_name=profile.full_name,
        education_level=profile.education_level,
        subjects=list(profile.subjects or []),
        updated_at=profile.updated_at,
    )


def serialize_account(user: User, include_history: bool = False) -> AccountOut:
    profile = user.profile
    history = (
        sorted(user.status_history, key=lambda item: item.changed_at)
        if include_history
        else []
    )
    return AccountOut(
        id=user.id,
        email=user.email,
        full_name=profile.full_name if profile else None,
        role=user.role,
        status=user.status,
        education_level=profile.education_level if profile else None,
        subjects=list(profile.subjects or []) if profile else [],
        created_at=user.created_at,
        updated_at=user.updated_at,
        deleted_at=user.deleted_at,
        status_history=history if include_history else [],
    )


def serialize_space(space: StudySpace) -> SpaceOut:
    items = [item for item in space.items if item.deleted_at is None]
    items.sort(key=lambda item: item.created_at)
    return SpaceOut(
        id=space.id,
        user_id=space.user_id,
        created_at=space.created_at,
        items=items,
    )
