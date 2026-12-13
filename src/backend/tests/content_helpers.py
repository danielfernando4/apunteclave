"""Utilidades de siembra para los tests del módulo de materias y apuntes."""

from __future__ import annotations

from tests.helpers import (
    auth,
    create_approved_student,
    login_token,
    make_manual_session,
    register_student,
    setup_admin,
)

ACCESS_API = "/api/acceso_perfil_de_estudio_y_administraci_n_de_cuentas"
API = "/api/materias_y_apuntes_de_estudio"

DEFAULT_NOTE = {
    "title": "Derivadas parciales",
    "content": "Regla de la cadena y derivadas parciales de segundo orden.",
    "note_date": "2024-05-10",
}


def admin_token(client) -> str:
    return setup_admin(client)["access_token"]


def approved_student(client, token: str, email: str, full_name: str = "Estudiante Uno") -> str:
    create_approved_student(client, token, email=email, full_name=full_name)
    return login_token(client, email)


def pending_session(client, email: str = "pendiente@example.com"):
    account = register_student(client, email=email)
    token = f"pending-session-{email}"
    make_manual_session(account["id"], token)
    return account, token


def cancelled_session(client, token: str, email: str):
    account = create_approved_student(client, token, email=email)
    client.post(
        f"{ACCESS_API}/admin/cuentas/{account['id']}/cancelar",
        headers=auth(token),
    )
    student_token = f"cancelled-session-{email}"
    make_manual_session(account["id"], student_token)
    return account, student_token


def deleted_session(client, token: str, email: str):
    account = create_approved_student(client, token, email=email)
    client.delete(
        f"{ACCESS_API}/admin/cuentas/{account['id']}", headers=auth(token)
    )
    student_token = f"deleted-session-{email}"
    make_manual_session(account["id"], student_token)
    return account, student_token


def create_subject(client, token: str, name: str = "Matemáticas") -> dict:
    response = client.post(
        f"{API}/materias", json={"name": name}, headers=auth(token)
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_note(
    client,
    token: str,
    subject_id: int,
    title: str = DEFAULT_NOTE["title"],
    content: str = DEFAULT_NOTE["content"],
    note_date: str = DEFAULT_NOTE["note_date"],
) -> dict:
    response = client.post(
        f"{API}/materias/{subject_id}/apuntes",
        json={"title": title, "content": content, "note_date": note_date},
        headers=auth(token),
    )
    assert response.status_code == 201, response.text
    return response.json()
