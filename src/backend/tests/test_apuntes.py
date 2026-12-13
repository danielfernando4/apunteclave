"""Tests de integración de apuntes y búsqueda (REQ-04 a REQ-08)."""

from __future__ import annotations

from backend.database import SessionLocal
from backend.materias_y_apuntes_de_estudio.models import Note
from tests.content_helpers import (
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


def _note_state(note_id: int) -> Note | None:
    with SessionLocal() as db:
        return db.get(Note, note_id)


def _payload(title="Título actualizado", content="Contenido actualizado", note_date="2024-06-01"):
    return {"title": title, "content": content, "note_date": note_date}


def test_req_04_ac1_create_note_positive(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-crear@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload("Derivadas parciales", "Regla de la cadena", "2024-05-10"),
        headers=auth(student_token),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Derivadas parciales"
    assert body["subject_id"] == subject["id"]
    assert body["owner_user_id"] > 0


def test_req_04_ac2_empty_title_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-titulo-vacio@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload("   ", "Contenido válido"),
        headers=auth(student_token),
    )
    assert response.status_code == 422
    messages = " ".join(item["msg"] for item in response.json()["detail"])
    assert "título del apunte es obligatorio" in messages.lower()


def test_req_04_ac3_empty_content_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-contenido-vacio@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload("Título válido", "   "),
        headers=auth(student_token),
    )
    assert response.status_code == 422
    messages = " ".join(item["msg"] for item in response.json()["detail"])
    assert "contenido del apunte es obligatorio" in messages.lower()


def test_req_04_ac4_foreign_subject_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-ajena-dueno@example.com")
    intruder = approved_student(client, token, "apunte-ajena-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload(),
        headers=auth(intruder),
    )
    assert response.status_code == 403


def test_req_04_ac5_subject_not_found_404(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-sin-materia@example.com")
    response = client.post(
        f"{API}/materias/999999/apuntes",
        json=_payload(),
        headers=auth(student_token),
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La materia no fue encontrada"


def test_req_04_ac6_pending_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-pendiente-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, pending_token = pending_session(client, "apunte-pendiente@example.com")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload(),
        headers=auth(pending_token),
    )
    assert response.status_code == 403


def test_req_04_ac7_cancelled_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-cancelado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, cancelled_token = cancelled_session(client, token, "apunte-cancelado@example.com")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload(),
        headers=auth(cancelled_token),
    )
    assert response.status_code == 403


def test_req_04_ac8_deleted_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-eliminado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    _, deleted_token = deleted_session(client, token, "apunte-eliminado@example.com")
    response = client.post(
        f"{API}/materias/{subject['id']}/apuntes",
        json=_payload(),
        headers=auth(deleted_token),
    )
    assert response.status_code == 403


def test_req_04_ac9_note_persisted_with_date(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-fecha@example.com")
    subject = create_subject(client, student_token, "Historia")
    note = create_note(
        client, student_token, subject["id"], note_date="2024-05-10"
    )
    listed = client.get(
        f"{API}/materias/{subject['id']}/apuntes", headers=auth(student_token)
    ).json()
    assert [item["id"] for item in listed] == [note["id"]]
    assert listed[0]["note_date"] == "2024-05-10"


def test_req_04_unauthorized_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.post(
        f"{API}/materias/1/apuntes", json=_payload()
    )
    assert response.status_code == 401


def test_req_05_ac1_edit_own_apunte_success(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-editar@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.put(
        f"{API}/apuntes/{note['id']}",
        json=_payload("Derivadas", "Regla de la cadena y gradiente", "2024-06-02"),
        headers=auth(student_token),
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Derivadas"
    assert response.json()["content"] == "Regla de la cadena y gradiente"


def test_req_05_ac2_empty_titulo_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-editar-titulo@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.put(
        f"{API}/apuntes/{note['id']}",
        json=_payload("   ", "Contenido"),
        headers=auth(student_token),
    )
    assert response.status_code == 422
    assert _note_state(note["id"]).title == "Derivadas parciales"


def test_req_05_ac3_empty_contenido_rejected(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-editar-contenido@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.put(
        f"{API}/apuntes/{note['id']}",
        json=_payload("Título", "   "),
        headers=auth(student_token),
    )
    assert response.status_code == 422
    assert _note_state(note["id"]).content.startswith("Regla de la cadena")


def test_req_05_ac4_edit_foreign_apunte_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-editar-dueno@example.com")
    intruder = approved_student(client, token, "apunte-editar-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    response = client.put(
        f"{API}/apuntes/{note['id']}", json=_payload(), headers=auth(intruder)
    )
    assert response.status_code == 403
    assert _note_state(note["id"]).title == "Derivadas parciales"


def test_req_05_ac5_edit_missing_apunte_not_found(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-editar-missing@example.com")
    response = client.put(
        f"{API}/apuntes/999999", json=_payload(), headers=auth(student_token)
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "El apunte no fue encontrado"


def test_req_05_ac6_pending_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-editar-pendiente-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, pending_token = pending_session(client, "apunte-editar-pendiente@example.com")
    response = client.put(
        f"{API}/apuntes/{note['id']}", json=_payload(), headers=auth(pending_token)
    )
    assert response.status_code == 403


def test_req_05_ac7_cancelled_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-editar-cancelado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, cancelled_token = cancelled_session(
        client, token, "apunte-editar-cancelado@example.com"
    )
    response = client.put(
        f"{API}/apuntes/{note['id']}", json=_payload(), headers=auth(cancelled_token)
    )
    assert response.status_code == 403


def test_req_05_ac8_deleted_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-editar-eliminado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, deleted_token = deleted_session(
        client, token, "apunte-editar-eliminado@example.com"
    )
    response = client.put(
        f"{API}/apuntes/{note['id']}", json=_payload(), headers=auth(deleted_token)
    )
    assert response.status_code == 403


def test_req_05_ac9_materia_id_preserved(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-materia-fija@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.put(
        f"{API}/apuntes/{note['id']}",
        json={**_payload(), "subject_id": 999999},
        headers=auth(student_token),
    )
    assert response.status_code == 200
    assert response.json()["subject_id"] == subject["id"]
    listed = client.get(
        f"{API}/materias/{subject['id']}/apuntes", headers=auth(student_token)
    ).json()
    assert [item["id"] for item in listed] == [note["id"]]


def test_req_05_unauthenticated_401(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-editar-noauth@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    client.cookies.clear()
    response = client.put(f"{API}/apuntes/{note['id']}", json=_payload())
    assert response.status_code == 401


def test_req_06_ac1_delete_own_apunte_success(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-borrar@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    response = client.delete(f"{API}/apuntes/{note['id']}", headers=auth(student_token))
    assert response.status_code == 204
    assert _note_state(note["id"]).deleted_at is not None
    assert client.get(f"{API}/apuntes/{note['id']}", headers=auth(student_token)).status_code == 404


def test_req_06_ac2_delete_foreign_apunte_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-borrar-dueno@example.com")
    intruder = approved_student(client, token, "apunte-borrar-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    response = client.delete(f"{API}/apuntes/{note['id']}", headers=auth(intruder))
    assert response.status_code == 403
    assert _note_state(note["id"]).deleted_at is None


def test_req_06_ac3_delete_missing_apunte_not_found(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-borrar-missing@example.com")
    response = client.delete(f"{API}/apuntes/999999", headers=auth(student_token))
    assert response.status_code == 404


def test_req_06_ac4_pending_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-borrar-pendiente-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, pending_token = pending_session(client, "apunte-borrar-pendiente@example.com")
    response = client.delete(f"{API}/apuntes/{note['id']}", headers=auth(pending_token))
    assert response.status_code == 403


def test_req_06_ac5_cancelled_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-borrar-cancelado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, cancelled_token = cancelled_session(
        client, token, "apunte-borrar-cancelado@example.com"
    )
    response = client.delete(f"{API}/apuntes/{note['id']}", headers=auth(cancelled_token))
    assert response.status_code == 403


def test_req_06_ac6_deleted_account_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "apunte-borrar-eliminado-dueno@example.com")
    subject = create_subject(client, owner, "Física")
    note = create_note(client, owner, subject["id"])
    _, deleted_token = deleted_session(
        client, token, "apunte-borrar-eliminado@example.com"
    )
    response = client.delete(f"{API}/apuntes/{note['id']}", headers=auth(deleted_token))
    assert response.status_code == 403


def test_req_06_ac7_other_apuntes_untouched(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-otros@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    first = create_note(client, student_token, subject["id"], title="Primero")
    second = create_note(client, student_token, subject["id"], title="Segundo")
    client.delete(f"{API}/apuntes/{first['id']}", headers=auth(student_token))
    listed = client.get(
        f"{API}/materias/{subject['id']}/apuntes", headers=auth(student_token)
    ).json()
    assert [item["id"] for item in listed] == [second["id"]]


def test_req_06_ac8_other_accounts_untouched(client):
    token = admin_token(client)
    first = approved_student(client, token, "apunte-cuentas-uno@example.com")
    second = approved_student(client, token, "apunte-cuentas-dos@example.com")
    first_subject = create_subject(client, first, "Álgebra")
    first_note = create_note(client, first, first_subject["id"], title="Propio")
    second_subject = create_subject(client, second, "Álgebra")
    second_note = create_note(client, second, second_subject["id"], title="Ajeno")
    client.delete(f"{API}/apuntes/{first_note['id']}", headers=auth(first))
    listed = client.get(
        f"{API}/materias/{second_subject['id']}/apuntes", headers=auth(second)
    ).json()
    assert [item["id"] for item in listed] == [second_note["id"]]


def test_req_06_unauthenticated_401(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "apunte-borrar-noauth@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    note = create_note(client, student_token, subject["id"])
    client.cookies.clear()
    response = client.delete(f"{API}/apuntes/{note['id']}")
    assert response.status_code == 401
    assert _note_state(note["id"]).deleted_at is None


def test_req_07_ac1_search_by_keyword(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "buscar-keyword@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    match = create_note(
        client,
        student_token,
        subject["id"],
        title="Derivadas",
        content="Uso del gradiente en cálculo",
    )
    create_note(client, student_token, subject["id"], title="Historia", content="Revolución")
    response = client.get(f"{API}/apuntes?q=gradiente", headers=auth(student_token))
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [match["id"]]
    assert response.json()["total"] == 1


def test_req_07_ac2_filter_by_own_materia(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "buscar-materia@example.com")
    first = create_subject(client, student_token, "Matemáticas")
    second = create_subject(client, student_token, "Historia")
    first_note = create_note(client, student_token, first["id"], title="Álgebra")
    create_note(client, student_token, second["id"], title="Revolución")
    response = client.get(
        f"{API}/apuntes?materia_id={first['id']}", headers=auth(student_token)
    )
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [first_note["id"]]


def test_req_07_ac3_combined_filter_and_keyword(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "buscar-combinado@example.com")
    first = create_subject(client, student_token, "Matemáticas")
    second = create_subject(client, student_token, "Historia")
    match = create_note(
        client, student_token, first["id"], title="Gradiente", content="Cálculo vectorial"
    )
    create_note(client, student_token, first["id"], title="Límites", content="Continuidad")
    create_note(
        client, student_token, second["id"], title="Gradiente", content="Otro contexto"
    )
    response = client.get(
        f"{API}/apuntes?materia_id={first['id']}&q=gradiente",
        headers=auth(student_token),
    )
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [match["id"]]


def test_req_07_ac4_no_results_empty(client):
    token = admin_token(client)
    student_token = approved_student(client, token, "buscar-vacio@example.com")
    subject = create_subject(client, student_token, "Matemáticas")
    create_note(client, student_token, subject["id"])
    response = client.get(f"{API}/apuntes?q=inexistente", headers=auth(student_token))
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["message"] == "No se encontraron apuntes con los criterios indicados"


def test_req_07_ac5_foreign_materia_forbidden(client):
    token = admin_token(client)
    owner = approved_student(client, token, "buscar-ajena-dueno@example.com")
    intruder = approved_student(client, token, "buscar-ajena-intruso@example.com")
    subject = create_subject(client, owner, "Física")
    response = client.get(
        f"{API}/apuntes?materia_id={subject['id']}", headers=auth(intruder)
    )
    assert response.status_code == 403


def test_req_07_ac6_pending_account_forbidden(client):
    admin_token(client)
    _, pending_token = pending_session(client, "buscar-pendiente@example.com")
    response = client.get(f"{API}/apuntes", headers=auth(pending_token))
    assert response.status_code == 403


def test_req_07_ac7_cancelled_account_forbidden(client):
    token = admin_token(client)
    _, cancelled_token = cancelled_session(client, token, "buscar-cancelado@example.com")
    response = client.get(f"{API}/apuntes", headers=auth(cancelled_token))
    assert response.status_code == 403


def test_req_07_ac8_deleted_account_forbidden(client):
    token = admin_token(client)
    _, deleted_token = deleted_session(client, token, "buscar-eliminado@example.com")
    response = client.get(f"{API}/apuntes", headers=auth(deleted_token))
    assert response.status_code == 403


def test_req_07_ac9_results_scoped_to_owner(client):
    token = admin_token(client)
    first = approved_student(client, token, "buscar-owner-uno@example.com")
    second = approved_student(client, token, "buscar-owner-dos@example.com")
    first_subject = create_subject(client, first, "Matemáticas")
    second_subject = create_subject(client, second, "Matemáticas")
    first_note = create_note(client, first, first_subject["id"], title="Derivadas")
    create_note(client, second, second_subject["id"], title="Derivadas ajenas")
    response = client.get(f"{API}/apuntes?q=derivadas", headers=auth(first))
    assert [item["id"] for item in response.json()["items"]] == [first_note["id"]]


def test_req_07_unauthenticated_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.get(f"{API}/apuntes")
    assert response.status_code == 401


def test_req_08_ac1_unauthenticated_forbidden(client):
    admin_token(client)
    client.cookies.clear()
    assert client.get(f"{API}/materias").status_code == 401
    assert client.get(f"{API}/apuntes").status_code == 401


def test_req_08_ac2_pending_account_forbidden(client):
    admin_token(client)
    _, pending_token = pending_session(client, "privacidad-pendiente@example.com")
    assert client.get(f"{API}/materias", headers=auth(pending_token)).status_code == 403
    assert client.get(f"{API}/apuntes", headers=auth(pending_token)).status_code == 403


def test_req_08_ac3_cancelled_account_forbidden(client):
    token = admin_token(client)
    _, cancelled_token = cancelled_session(
        client, token, "privacidad-cancelado@example.com"
    )
    assert client.get(f"{API}/materias", headers=auth(cancelled_token)).status_code == 403
    assert client.get(f"{API}/apuntes", headers=auth(cancelled_token)).status_code == 403


def test_req_08_ac4_deleted_account_forbidden(client):
    token = admin_token(client)
    _, deleted_token = deleted_session(client, token, "privacidad-eliminado@example.com")
    assert client.get(f"{API}/materias", headers=auth(deleted_token)).status_code == 403
    assert client.get(f"{API}/apuntes", headers=auth(deleted_token)).status_code == 403
