"""Utilidades compartidas por los tests de integración del módulo."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import (
    Session as SessionModel,
)
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import (
    StudySpace,
    StudySpaceItem,
    User,
)
from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.security import (
    hash_token,
)
from backend.database import SessionLocal

API = "/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas"

ADMIN_PAYLOAD = {
    "full_name": "Administrador Principal",
    "email": "admin@example.com",
    "password": "AdminSegura2024",
    "password_confirm": "AdminSegura2024",
}

STUDENT_PASSWORD = "Estudio2024"


def setup_admin(client, payload: dict | None = None) -> dict:
    response = client.post(f"{API}/setup", json=payload or ADMIN_PAYLOAD)
    assert response.status_code == 201, response.text
    return response.json()


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def login(client, email: str, password: str):
    return client.post(f"{API}/auth/login", json={"email": email, "password": password})


def register_student(
    client,
    email: str = "estudiante1@example.com",
    full_name: str = "Estudiante Uno",
    education_level: str = "Secundaria",
    subjects: list[str] | None = None,
    password: str = STUDENT_PASSWORD,
) -> dict:
    payload = {
        "full_name": full_name,
        "email": email,
        "password": password,
        "password_confirm": password,
        "education_level": education_level,
        "subjects": subjects or ["Matemáticas", "Historia"],
    }
    response = client.post(f"{API}/auth/register", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def approve_account(client, admin_token: str, account_id: int) -> dict:
    response = client.post(
        f"{API}/admin/cuentas/{account_id}/aprobar", headers=auth(admin_token)
    )
    assert response.status_code == 200, response.text
    return response.json()


def create_approved_student(
    client,
    admin_token: str,
    email: str = "estudiante1@example.com",
    full_name: str = "Estudiante Uno",
) -> dict:
    account = register_student(client, email=email, full_name=full_name)
    return approve_account(client, admin_token, account["id"])


def login_token(client, email: str, password: str = STUDENT_PASSWORD) -> str:
    response = login(client, email, password)
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def make_manual_session(user_id: int, token: str) -> str:
    with SessionLocal() as db:
        db.add(
            SessionModel(
                token_hash=hash_token(token),
                user_id=user_id,
                expires_at=datetime.now(UTC) + timedelta(hours=1),
            )
        )
        db.commit()
    return token


def get_user(email: str) -> User | None:
    with SessionLocal() as db:
        from sqlalchemy import select

        return db.execute(
            select(User).where(User.email == email.lower())
        ).scalar_one_or_none()


def add_space_item(user_id: int, title: str) -> int:
    with SessionLocal() as db:
        from sqlalchemy import select

        space = db.execute(
            select(StudySpace).where(StudySpace.user_id == user_id)
        ).scalar_one()
        item = StudySpaceItem(
            study_space_id=space.id, owner_user_id=user_id, title=title
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item.id


def get_space_items(user_id: int) -> list[StudySpaceItem]:
    with SessionLocal() as db:
        from sqlalchemy import select

        space = db.execute(
            select(StudySpace).where(StudySpace.user_id == user_id)
        ).scalar_one()
        return (
            db.execute(
                select(StudySpaceItem).where(StudySpaceItem.study_space_id == space.id)
            )
            .scalars()
            .all()
        )
