"""Rutas HTTP del módulo de acceso, perfil y administración de cuentas."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session as OrmSession
from sqlalchemy.orm import selectinload

from backend.database import get_db

from . import services
from .models import Session, User, UserProfile, utcnow
from .schemas import (
    AccountOut,
    LoginRequest,
    ProfileOut,
    ProfileUpdate,
    RegisterRequest,
    SessionResponse,
    SetupRequest,
    SetupStatus,
    SpaceOut,
    UserOut,
)
from .security import (
    clear_session_cookie,
    create_session,
    get_current_session,
    get_current_user,
    require_admin,
    require_approved_user,
    set_session_cookie,
)

router = APIRouter()


def _get_or_create_profile(db: OrmSession, user: User) -> UserProfile:
    profile = db.get(UserProfile, user.id)
    if profile is None:
        profile = UserProfile(
            user_id=user.id,
            full_name=user.email,
            education_level="No especificado",
            subjects=[],
        )
        db.add(profile)
        db.flush()
    return profile


@router.get("/setup-status", response_model=SetupStatus)
def setup_status(db: OrmSession = Depends(get_db)) -> SetupStatus:
    return SetupStatus(completed=services.admin_exists(db))


@router.post("/setup", status_code=status.HTTP_201_CREATED, response_model=SessionResponse)
def run_setup(
    payload: SetupRequest,
    response: Response,
    db: OrmSession = Depends(get_db),
) -> SessionResponse:
    if services.admin_exists(db):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=services.MSG_SETUP_COMPLETED,
        )
    user, token = services.create_admin_account(db, payload)
    set_session_cookie(response, token)
    return SessionResponse(access_token=token, user=services.serialize_user(user))


@router.post(
    "/auth/register", status_code=status.HTTP_201_CREATED, response_model=UserOut
)
def register(
    payload: RegisterRequest, db: OrmSession = Depends(get_db)
) -> UserOut:
    user = services.register_student(db, payload)
    return services.serialize_user(user)


@router.post("/auth/login", response_model=SessionResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: OrmSession = Depends(get_db),
) -> SessionResponse:
    user = services.authenticate_user(db, payload.email, payload.password)
    token = create_session(db, user)
    db.commit()
    set_session_cookie(response, token)
    return SessionResponse(access_token=token, user=services.serialize_user(user))


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    session: Session = Depends(get_current_session),
    db: OrmSession = Depends(get_db),
) -> Response:
    session.revoked_at = utcnow()
    db.commit()
    clear_session_cookie(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return services.serialize_user(user)


@router.get("/perfil", response_model=ProfileOut)
def get_profile(
    user: User = Depends(require_approved_user),
    db: OrmSession = Depends(get_db),
) -> ProfileOut:
    return services.serialize_profile(_get_or_create_profile(db, user))


@router.put("/perfil", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    user: User = Depends(require_approved_user),
    db: OrmSession = Depends(get_db),
) -> ProfileOut:
    profile = _get_or_create_profile(db, user)
    profile.full_name = payload.full_name
    profile.education_level = payload.education_level
    profile.subjects = list(payload.subjects)
    profile.updated_at = utcnow()
    db.commit()
    db.refresh(profile)
    return services.serialize_profile(profile)


@router.put("/perfil/{user_id}", response_model=ProfileOut)
def update_profile_by_id(
    user_id: int,
    payload: ProfileUpdate,
    user: User = Depends(require_approved_user),
    db: OrmSession = Depends(get_db),
) -> ProfileOut:
    if user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    profile = _get_or_create_profile(db, user)
    profile.full_name = payload.full_name
    profile.education_level = payload.education_level
    profile.subjects = list(payload.subjects)
    profile.updated_at = utcnow()
    db.commit()
    db.refresh(profile)
    return services.serialize_profile(profile)


@router.get("/espacio", response_model=SpaceOut)
def get_space(
    user: User = Depends(require_approved_user),
    db: OrmSession = Depends(get_db),
) -> SpaceOut:
    space = services.ensure_study_space(db, user)
    return services.serialize_space(space)


@router.get("/espacio/{user_id}", response_model=SpaceOut)
def get_space_by_user(
    user_id: int,
    user: User = Depends(require_approved_user),
    db: OrmSession = Depends(get_db),
) -> SpaceOut:
    if user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    space = services.ensure_study_space(db, user)
    return services.serialize_space(space)


@router.get("/admin/cuentas", response_model=list[AccountOut])
def list_accounts(
    _admin: User = Depends(require_admin),
    db: OrmSession = Depends(get_db),
) -> list[AccountOut]:
    accounts = db.execute(
        select(User)
        .options(selectinload(User.profile))
        .where(User.role != "admin")
        .order_by(User.created_at.desc(), User.id.desc())
    ).scalars().all()
    return [services.serialize_account(account) for account in accounts]


@router.get("/admin/cuentas/{account_id}", response_model=AccountOut)
def get_account(
    account_id: int,
    _admin: User = Depends(require_admin),
    db: OrmSession = Depends(get_db),
) -> AccountOut:
    account = db.execute(
        select(User)
        .options(selectinload(User.profile), selectinload(User.status_history))
        .where(User.id == account_id, User.role != "admin")
    ).scalar_one_or_none()
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=services.MSG_NOT_FOUND,
        )
    return services.serialize_account(account, include_history=True)


@router.post(
    "/admin/cuentas/{account_id}/aprobar", response_model=AccountOut
)
def approve(
    account_id: int,
    _admin: User = Depends(require_admin),
    db: OrmSession = Depends(get_db),
) -> AccountOut:
    account = services.get_account_or_404(db, account_id)
    if account.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    account = services.approve_account(db, account)
    return services.serialize_account(account)


@router.post(
    "/admin/cuentas/{account_id}/cancelar", response_model=AccountOut
)
def cancel(
    account_id: int,
    _admin: User = Depends(require_admin),
    db: OrmSession = Depends(get_db),
) -> AccountOut:
    account = services.get_account_or_404(db, account_id)
    if account.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    account = services.cancel_account(db, account)
    return services.serialize_account(account)


@router.delete(
    "/admin/cuentas/{account_id}", response_model=AccountOut
)
def delete(
    account_id: int,
    _admin: User = Depends(require_admin),
    db: OrmSession = Depends(get_db),
) -> AccountOut:
    account = services.get_account_or_404(db, account_id)
    if account.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    account = services.delete_account(db, account)
    return services.serialize_account(account)
