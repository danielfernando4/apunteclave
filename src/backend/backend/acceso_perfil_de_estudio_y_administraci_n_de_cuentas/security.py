"""Utilidades de seguridad: hashing de contraseñas, tokens y dependencias."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session as OrmSession

from backend.database import get_db

from .models import Session, User, utcnow

SESSION_COOKIE_NAME = "session_token"
SESSION_TTL_MINUTES = int(os.getenv("SESSION_TTL_MINUTES", str(60 * 24)))
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_DKLEN = 32


def _scrypt_n() -> int:
    return 2**10 if os.getenv("TESTING") == "1" else 2**14


def hash_password(password: str) -> str:
    """Genera un hash seguro usando scrypt con sal aleatoria."""

    salt = secrets.token_bytes(16)
    n = _scrypt_n()
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=n,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_DKLEN,
    )
    return f"scrypt${n}${_SCRYPT_R}${_SCRYPT_P}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verifica una contraseña contra un hash almacenado."""

    try:
        algorithm, n_raw, r_raw, p_raw, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != "scrypt":
            return False
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n_raw),
            r=int(r_raw),
            p=int(p_raw),
            dklen=len(bytes.fromhex(digest_hex)),
        )
        return hmac.compare_digest(derived.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def generate_token() -> str:
    """Genera un token de sesión opaco con suficiente entropía."""

    return secrets.token_urlsafe(48)


def hash_token(token: str) -> str:
    """Devuelve el hash SHA-256 del token para persistirlo."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session(db: OrmSession, user: User) -> str:
    """Crea una sesión persistida y devuelve el token en claro."""

    token = generate_token()
    session = Session(
        token_hash=hash_token(token),
        user_id=user.id,
        expires_at=datetime.now(UTC) + timedelta(minutes=SESSION_TTL_MINUTES),
    )
    db.add(session)
    db.flush()
    return token


def _cookie_secure() -> bool:
    return os.getenv("ENVIRONMENT", "").lower() == "production" or (
        os.getenv("FORCE_SECURE_COOKIES") == "1"
    )


def set_session_cookie(response, token: str) -> None:
    """Adjunta la cookie de sesión HttpOnly a la respuesta."""

    secure = _cookie_secure()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_TTL_MINUTES * 60,
        httponly=True,
        samesite="none" if secure else "lax",
        secure=secure,
        path="/",
    )


def clear_session_cookie(response) -> None:
    """Elimina la cookie de sesión con los mismos atributos de seguridad."""

    secure = _cookie_secure()
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        samesite="none" if secure else "lax",
        secure=secure,
    )


def extract_token(request: Request) -> str | None:
    """Obtiene el token desde la cabecera Authorization o desde la cookie."""

    header = request.headers.get("Authorization", "")
    if header.lower().startswith("bearer "):
        token = header[7:].strip()
        if token:
            return token
    cookie_token = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_token:
        return cookie_token
    return None


def get_current_session(
    request: Request, db: OrmSession = Depends(get_db)
) -> Session:
    """Valida el token y devuelve la sesión activa o 401."""

    token = extract_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado"
        )
    session = db.execute(
        select(Session).where(Session.token_hash == hash_token(token))
    ).scalar_one_or_none()
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado"
        )
    now = utcnow()
    if session.revoked_at is not None or session.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado"
        )
    return session


def get_current_user(
    session: Session = Depends(get_current_session),
    db: OrmSession = Depends(get_db),
) -> User:
    """Devuelve el usuario de la sesión activa."""

    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado"
        )
    return user


def get_current_user_optional(
    request: Request, db: OrmSession = Depends(get_db)
) -> User | None:
    """Devuelve el usuario actual o None ante cualquier token inválido."""

    try:
        token = extract_token(request)
        if not token:
            return None
        session = db.execute(
            select(Session).where(Session.token_hash == hash_token(token))
        ).scalar_one_or_none()
        if session is None or session.revoked_at is not None:
            return None
        if session.expires_at <= utcnow():
            return None
        return db.get(User, session.user_id)
    except Exception:  # noqa: BLE001 - cualquier token inválido debe degradar a None
        return None


def status_forbidden_message(user: User) -> str:
    """Devuelve el mensaje de error adecuado según el estado de la cuenta."""

    if user.status == "pending":
        return "La cuenta está pendiente de aprobación"
    return "La cuenta no está habilitada"


def require_approved_user(
    user: User = Depends(get_current_user),
) -> User:
    """Exige una cuenta aprobada para acceder a recursos personales."""

    if user.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=status_forbidden_message(user),
        )
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Exige el rol de administrador aprobado."""

    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No autorizado"
        )
    if user.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=status_forbidden_message(user),
        )
    return user
