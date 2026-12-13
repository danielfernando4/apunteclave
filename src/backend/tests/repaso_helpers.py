"""Utilidades de siembra para los tests del módulo de material de repaso."""

from __future__ import annotations

import sqlalchemy as sa

from backend.conexi_n_de_la_clave_de_deepseek.models import DeepSeekCredential
from backend.database import SessionLocal
from backend.generaci_n_de_material_de_repaso_con_ia.models import ReviewMaterial
from tests.content_helpers import create_note, create_subject, pending_session
from tests.helpers import (
    auth,
    create_approved_student,
    get_user,
    login_token,
    setup_admin,
)

REPASO_API = "/api/generaci_n_de_material_de_repaso_con_ia"
DEEPSEEK_API = "/api/conexi_n_de_la_clave_de_deepseek"
MATERIAS_API = "/api/materias_y_apuntes_de_estudio"

STUB_KEY = "sk-deepseek-e2e-repaso-1234567890"
SECRET_KEY = "sk-deepseek-e2e-SUPERSECRET987654"
LONG_CONTENT = (
    "La célula es la unidad básica de la vida y contiene organelos como el "
    "núcleo, las mitocondrias y el retículo endoplasmático. Las mitocondrias "
    "producen energía mediante la respiración celular y el núcleo almacena el "
    "material genético y coordina las funciones celulares. "
) * 2
SHORT_CONTENT = "Texto demasiado corto para generar material."


def bootstrap(client, email: str = "estudiante@example.com"):
    """Crea el administrador y un estudiante aprobado con sesión."""

    admin = setup_admin(client)["access_token"]
    create_approved_student(
        client, admin, email=email, full_name="Estudiante Repaso"
    )
    token = login_token(client, email)
    return admin, token


def add_student(client, admin: str, email: str = "otro@example.com") -> str:
    """Registra y aprueba otro estudiante, devolviendo su sesión."""

    create_approved_student(client, admin, email=email, full_name="Otro Estudiante")
    return login_token(client, email)


def pending_student_session(client, email: str = "pendiente@example.com"):
    """Crea el administrador y devuelve una sesión de cuenta pendiente."""

    setup_admin(client)
    return pending_session(client, email)


def register_key(client, token: str, key: str = STUB_KEY) -> dict:
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": key}, headers=auth(token)
    )
    assert response.status_code == 201, response.text
    return response.json()


def seed_subject_note(
    client,
    token: str,
    name: str = "Biología",
    title: str = "La célula y sus organelos",
    content: str = LONG_CONTENT,
):
    subject = create_subject(client, token, name)
    note = create_note(client, token, subject["id"], title=title, content=content)
    return subject, note


def ready_student(client, email: str = "estudiante@example.com"):
    """Estudiante aprobado con clave de prueba, materia y apunte."""

    admin, token = bootstrap(client, email)
    register_key(client, token)
    subject, note = seed_subject_note(client, token)
    return admin, token, subject, note


def set_credential_status(email: str, status: str) -> None:
    with SessionLocal() as db:
        user = get_user(email)
        assert user is not None
        credential = db.execute(
            sa.select(DeepSeekCredential).where(
                DeepSeekCredential.user_id == user.id
            )
        ).scalar_one()
        credential.status = status
        db.commit()


def material_count(email: str) -> int:
    user = get_user(email)
    assert user is not None
    with SessionLocal() as db:
        return int(
            db.execute(
                sa.select(sa.func.count(ReviewMaterial.id)).where(
                    ReviewMaterial.owner_user_id == user.id,
                    ReviewMaterial.deleted_at.is_(None),
                )
            ).scalar_one()
        )


def generate(client, token: str, note_ids: list[int], kind: str = "guia"):
    return client.post(
        f"{REPASO_API}/generar",
        json={"note_ids": note_ids, "kind": kind},
        headers=auth(token),
    )


def generate_cards(client, token: str, note_ids: list[int]):
    return client.post(
        f"{REPASO_API}/tarjetas",
        json={"note_ids": note_ids},
        headers=auth(token),
    )


def material_payload(client, token: str, kind: str = "guia") -> dict:
    """Genera material para un estudiante ya sembrado y devuelve el cuerpo."""

    _subject, note = seed_subject_note(client, token, name="Material")
    response = generate(client, token, [note["id"]], kind)
    assert response.status_code == 201, response.text
    return response.json()
