"""Tests de integración de materias (REQ-01, REQ-02, REQ-03, REQ-08)."""

from __future__ import annotations

import sqlalchemy as sa

from backend.database import SessionLocal
from backend.materias_y_apuntes_de_estudio.models import Note, Subject
from tests.content_helpers import (
    ACCESS_API,
    API,
    admin_token,
    approved_student,
    cancelled_session,
    create_note,
    create_subject,
    deleted_session,
    pending_session,
)
from tests.helpers import auth


def _subject_state(subject_id: int) -> Subject | None:
    with SessionLocal() as db:
        return db.get(Subject, subject_id)


def _note_state(note_id: int) -> Note | None:
    with SessionLocal() as db:
        return db.get(Note, note_id)


def _count_subjects(owner_user_id: int) -> int:
    with SessionLocal() as db:
        stmt = sa.select(sa.func.count(Subject.id)).where(
            Subject.owner_user_id == owner_user_id
        )
        return int(db.execute(stmt).scalar_one())


def test_req_01_ac1_create_subject_positive(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "materia-crear@example.com")
    response = client.post(
        f"{API}/materias", json={"name": "  Matemáticas  "}, headers=auth(student_token)
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Matemáticas"
    assert body["owner_user_id"] > 0
    listed = client.get(f"{API}/materias", headers=auth(student_token))
    assert listed.status_code == 200
    assert [item["name"] for item in listed.json()] == ["Matemáticas"]


def test_req_01_ac2_empty_name_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "materia-vacia@example.com")
    response = client.post(
        f"{API}/materias", json={"name": "   "}, headers=auth(student_token)
    )
    assert response.status_code == 422
    messages = " ".join(item["msg"] for item in response.json()["detail"])
    assert "nombre de la materia es obligatorio" in messages.lower()
    assert client.get(f"{API}/materias", headers=auth(student_token)).json() == []


def test_req_01_ac3_duplicate_name_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "materia-duplicada@example.com")
    create_subject(client, student_token, "Historia")
    response = client.post(
        f"{API}/materias", json={"name": "historia"}, headers=auth(student_token)
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Ya existe una materia con esa denominación"


def test_req_01_ac4_pending_account_forbidden(client):
    admin_token(client)
    account, pending_token = pending_session(client, "materia-pendiente@example.com")
    response = client.post(
        f"{API}/materias", json={"name": "Física"}, headers=auth(pending_token)
    )
    assert response.status_code == 403
    assert _count_subjects(account["id"]) == 0


def test_req_01_ac5_cancelled_account_forbidden(client):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "materia-cancelada@example.com"
    )
    response = client.post(
        f"{API}/materias", json={"name": "Química"}, headers=auth(cancelled_token)
    )
    assert response.status_code == 403
    assert _count_subjects(account["id"]) == 0


def test_req_01_ac6_deleted_account_forbidden(client):
    token = admin_token(client)
    account, deleted_token = deleted_session(
        client, token, "materia-eliminada@example.com"
    )
    response = client.post(
        f"{API}/materias", json={"name": "Biología"}, headers=auth(deleted_token)
    )
    assert response.status_code == 403
    assert _count_subjects(account["id"]) == 0


def test_req_01_ac7_subject_isolated_by_owner(client):
    token = admin_token(client)
    first = approved_student(client, token, "aislado-uno@example.com")
    second = approved_student(client, token, "aislado-dos@example.com")
    create_subject(client, first, "Álgebra")
    create_subject(client, second, "Geometría")
    first_names = [item["name"] for item in client.get(f"{API}/materias", headers=auth(first)).json()]
    second_names = [item["name"] for item in client.get(f"{API}/materias", headers=auth(second)).json()]
    assert first_names == ["Álgebra"]
    assert second_names == ["Geometría"]


def test_req_01_unauthorized_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.post(f"{API}/materias", json={"name": "Sin sesión"})
    assert response.status_code == 401


def test_req_02_ac1_rename_subject_positive(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Matemáticas Avanzadas"},
        headers=auth(student_token),
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Matemáticas Avanzadas"
    listed = client.get(f"{API}/materias", headers=auth(student_token)).json()
    assert listed[0]["name"] == "Matemáticas Avanzadas"


def test_req_02_ac2_empty_name_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar-vacio@example.com")
    subject = create_subject(client, student_token, "Historia")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "   "},
        headers=auth(student_token),
    )
    assert response.status_code == 422
    assert _subject_state(subject["id"]).name == "Historia"


def test_req_02_ac3_duplicate_name_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar-duplicado@example.com")
    first = create_subject(client, student_token, "Historia")
    second = create_subject(client, student_token, "Geografía")
    response = client.patch(
        f"{API}/materias/{second['id']}",
        json={"name": first["name"]},
        headers=auth(student_token),
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Ya existe una materia con esa denominación"
    assert _subject_state(second["id"]).name == "Geografía"


def test_req_02_ac4_foreign_subject_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "renombrar-dueno@example.com")
    intruder = approved_student(client, token, "renombrar-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Física Moderna"},
        headers=auth(intruder),
    )
    assert response.status_code == 403
    assert _subject_state(subject["id"]).name == "Física"


def test_req_02_ac5_pending_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "renombrar-pendiente-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, pending_token = pending_session(client, "renombrar-pendiente@example.com")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Otra"},
        headers=auth(pending_token),
    )
    assert response.status_code == 403


def test_req_02_ac6_cancelled_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "renombrar-cancelado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, cancelled_token = cancelled_session(
        client, token, "renombrar-cancelado@example.com"
    )
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Otra"},
        headers=auth(cancelled_token),
    )
    assert response.status_code == 403


def test_req_02_ac7_deleted_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "renombrar-eliminado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, deleted_token = deleted_session(client, token, "renombrar-eliminado@example.com")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Otra"},
        headers=auth(deleted_token),
    )
    assert response.status_code == 403


def test_req_02_ac8_notes_preserved_after_rename(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar-apuntes@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Matemáticas Aplicadas"},
        headers=auth(student_token),
    )
    assert response.status_code == 200
    notes = client.get(
        f"{API}/materias/{subject['id']}/apuntes", headers=auth(student_token)
    ).json()
    assert [item["id"] for item in notes] == [note["id"]]
    assert notes[0]["subject_id"] == subject["id"]


def test_req_02_not_found_404(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar-inexistente@example.com")
    response = client.patch(
        f"{API}/materias/999999",
        json={"name": "Nueva"},
        headers=auth(student_token),
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La materia no fue encontrada"


def test_req_02_unauthorized_401(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "renombrar-noauth@example.com")
    subject = create_subject(client, student_token, "Historia")
    client.cookies.clear()
    response = client.patch(f"{API}/materias/{subject['id']}", json={"name": "Otra"})
    assert response.status_code == 401


def test_req_03_ac1_delete_subject_cascades_notes(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "eliminar-materia@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.delete(
        f"{API}/materias/{subject['id']}", headers=auth(student_token)
    )
    assert response.status_code == 204
    assert response.headers.get("X-Apuntes-Eliminados") == "1"
    stored_subject = _subject_state(subject["id"])
    stored_note = _note_state(note["id"])
    assert stored_subject is not None and stored_subject.deleted_at is not None
    assert stored_note is not None and stored_note.deleted_at is not None
    assert client.get(f"{API}/materias", headers=auth(student_token)).json() == []


def test_req_03_ac2_delete_with_notes_requires_confirmation(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "eliminar-conteo@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    create_note(client, student_token, subject["id"])
    count = client.get(
        f"{API}/materias/{subject['id']}/apuntes/count", headers=auth(student_token)
    )
    assert count.status_code == 200
    assert count.json()["count"] == 1
    assert "apunte" in count.json()["warning"].lower()
    client.delete(f"{API}/materias/{subject['id']}", headers=auth(student_token))
    after = client.get(
        f"{API}/materias/{subject['id']}/apuntes/count", headers=auth(student_token)
    )
    assert after.status_code == 404


def test_req_03_ac3_foreign_subject_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "eliminar-dueno@example.com")
    intruder = approved_student(client, token, "eliminar-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.delete(f"{API}/materias/{subject['id']}", headers=auth(intruder))
    assert response.status_code == 403
    stored = _subject_state(subject["id"])
    assert stored is not None and stored.deleted_at is None


def test_req_03_ac4_not_found_404(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "eliminar-inexistente@example.com")
    response = client.delete(f"{API}/materias/999999", headers=auth(student_token))
    assert response.status_code == 404
    assert response.json()["detail"] == "La materia no fue encontrada"


def test_req_03_ac5_pending_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "eliminar-pendiente-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, pending_token = pending_session(client, "eliminar-pendiente@example.com")
    response = client.delete(f"{API}/materias/{subject['id']}", headers=auth(pending_token))
    assert response.status_code == 403


def test_req_03_ac6_cancelled_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "eliminar-cancelado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, cancelled_token = cancelled_session(
        client, token, "eliminar-cancelado@example.com"
    )
    response = client.delete(f"{API}/materias/{subject['id']}", headers=auth(cancelled_token))
    assert response.status_code == 403


def test_req_03_ac7_deleted_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "eliminar-eliminado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, deleted_token = deleted_session(client, token, "eliminar-eliminado@example.com")
    response = client.delete(f"{API}/materias/{subject['id']}", headers=auth(deleted_token))
    assert response.status_code == 403


def test_req_03_ac8_other_accounts_unaffected(client):
    token = admin_token(client)
    first = approved_student(client, token, "eliminar-otro-uno@example.com")
    second = approved_student(client, token, "eliminar-otro-dos@example.com")
    first_subject = create_subject(client, first, "Álgebra")
    second_subject = create_subject(client, second, "Álgebra")
    second_note = create_note(client, second, second_subject["id"])
    response = client.delete(
        f"{API}/materias/{first_subject['id']}", headers=auth(first)
    )
    assert response.status_code == 204
    remaining = client.get(f"{API}/materias", headers=auth(second)).json()
    assert [item["id"] for item in remaining] == [second_subject["id"]]
    notes = client.get(
        f"{API}/materias/{second_subject['id']}/apuntes", headers=auth(second)
    ).json()
    assert [item["id"] for item in notes] == [second_note["id"]]


def test_req_03_unauthorized_401(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "eliminar-noauth@example.com")
    subject = create_subject(client, student_token, "Historia")
    client.cookies.clear()
    response = client.delete(f"{API}/materias/{subject['id']}")
    assert response.status_code == 401
    assert _subject_state(subject["id"]).deleted_at is None


def test_req_08_ac5_list_only_own_content(client):
    token = admin_token(client)
    first = approved_student(client, token, "lista-uno@example.com")
    second = approved_student(client, token, "lista-dos@example.com")
    create_subject(client, first, "Álgebra")
    create_subject(client, first, "Cálculo")
    create_subject(client, second, "Historia")
    first_list = client.get(f"{API}/materias", headers=auth(first)).json()
    second_list = client.get(f"{API}/materias", headers=auth(second)).json()
    assert {item["name"] for item in first_list} == {"Álgebra", "Cálculo"}
    assert {item["name"] for item in second_list} == {"Historia"}


def test_req_08_ac6_read_foreign_materia_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "leer-ajena-dueno@example.com")
    intruder = approved_student(client, token, "leer-ajena-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.get(f"{API}/materias/{subject['id']}", headers=auth(intruder))
    assert response.status_code == 403


def test_req_08_ac7_update_foreign_content_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "editar-ajena-dueno@example.com")
    intruder = approved_student(client, token, "editar-ajena-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Intruso"},
        headers=auth(intruder),
    )
    assert response.status_code == 403
    assert _subject_state(subject["id"]).name == "Física"


def test_req_08_ac8_delete_foreign_content_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "borrar-ajena-dueno@example.com")
    intruder = approved_student(client, token, "borrar-ajena-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.delete(f"{API}/materias/{subject['id']}", headers=auth(intruder))
    assert response.status_code == 403
    assert _subject_state(subject["id"]).deleted_at is None


def test_req_08_ac9_account_deletion_cascades_content(client):
    token = admin_token(client)
    other = approved_student(client, token, "cascada-otro@example.com")
    account = client.post(
        f"{ACCESS_API}/auth/register",
        json={
            "full_name": "Estudiante Cascada",
            "email": "cascada@example.com",
            "password": "Estudio2024",
            "password_confirm": "Estudio2024",
            "education_level": "Secundaria",
            "subjects": ["Matemáticas"],
        },
    )
    assert account.status_code == 201
    account_id = account.json()["id"]
    client.post(
        f"{ACCESS_API}/admin/cuentas/{account_id}/aprobar", headers=auth(token)
    )
    from tests.helpers import login_token

    target_token = login_token(client, "cascada@example.com")
    subject = create_subject(client, target_token, "Historia")
    note = create_note(client, target_token, subject["id"])
    other_subject = create_subject(client, other, "Historia")
    response = client.delete(
        f"{ACCESS_API}/admin/cuentas/{account_id}", headers=auth(token)
    )
    assert response.status_code == 200
    stored_subject = _subject_state(subject["id"])
    stored_note = _note_state(note["id"])
    assert stored_subject is not None and stored_subject.deleted_at is not None
    assert stored_note is not None and stored_note.deleted_at is not None
    other_state = _subject_state(other_subject["id"])
    assert other_state is not None and other_state.deleted_at is None


def test_req_08_ac10_membership_checked_before_lookup(client):
    token = admin_token(client)
    owner = approved_student(client, token, "orden-dueno@example.com")
    intruder = approved_student(client, token, "orden-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    foreign = client.patch(
        f"{API}/materias/{subject['id']}",
        json={"name": "Cambio"},
        headers=auth(intruder),
    )
    assert foreign.status_code == 403
    missing = client.patch(
        f"{API}/materias/999999",
        json={"name": "Cambio"},
        headers=auth(intruder),
    )
    assert missing.status_code == 404
