"""Tests de generación y avisos del módulo de material de repaso con IA."""

from __future__ import annotations

import logging

import httpx

from backend.generaci_n_de_material_de_repaso_con_ia import services as repaso_services
from tests.content_helpers import (
    cancelled_session,
    deleted_session,
)
from tests.helpers import auth, setup_admin
from tests.repaso_helpers import (
    REPASO_API,
    SECRET_KEY,
    SHORT_CONTENT,
    add_student,
    bootstrap,
    generate,
    generate_cards,
    material_count,
    pending_student_session,
    ready_student,
    register_key,
    seed_subject_note,
    set_credential_status,
)


class _FailClient:
    def generate(self, kind: str, text: str, api_key: str) -> dict:
        raise httpx.ConnectError("fallo de comunicación simulado")


def _patch_provider_failure(monkeypatch) -> None:
    monkeypatch.setattr(
        repaso_services, "DeepSeekClient", lambda *args, **kwargs: _FailClient()
    )


def _note_from(payload: dict) -> list[int]:
    return list(payload["source_note_ids"])


def test_req_01_ac1_seleccion_valida_crea_material(client):
    _, token, subject, note = ready_student(client)
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["kind"] == "guia"
    assert body["status"] == "en_revision"
    assert body["subject_id"] == subject["id"]
    assert body["source_note_ids"] == [note["id"]]


def test_req_01_ac2_solo_apuntes_propios(client):
    admin, token, _subject, note = ready_student(client)
    other_token = add_student(client, admin, "otro2@example.com")
    _, other_note = seed_subject_note(client, other_token, name="Química")
    response = client.get(
        f"{REPASO_API}/apuntes-disponibles", headers=auth(token)
    )
    assert response.status_code == 200, response.text
    ids = {item["id"] for item in response.json()}
    assert note["id"] in ids
    assert other_note["id"] not in ids


def test_req_01_ac3_apunte_ajeno_403(client):
    admin, token, _, _ = ready_student(client)
    other_token = add_student(client, admin, "ajeno3@example.com")
    _, foreign_note = seed_subject_note(client, other_token, name="Física")
    response = generate(client, token, [foreign_note["id"]], "guia")
    assert response.status_code == 403, response.text
    assert material_count("estudiante@example.com") == 0


def test_req_01_ac4_apunte_inexistente_404(client):
    _, token, _, _ = ready_student(client)
    response = generate(client, token, [999999], "guia")
    assert response.status_code == 404, response.text


def test_req_01_ac5_sin_apuntes_422(client):
    _, token, _, _ = ready_student(client)
    response = generate(client, token, [], "guia")
    assert response.status_code == 422, response.text


def test_req_01_ac6_cuenta_pendiente_403(client):
    _, token = pending_student_session(client)
    response = generate(client, token, [1], "guia")
    assert response.status_code == 403, response.text


def test_req_01_ac7_cuenta_cancelada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada1@example.com")
    response = generate(client, token, [1], "guia")
    assert response.status_code == 403, response.text


def test_req_01_ac8_cuenta_eliminada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada1@example.com")
    response = generate(client, token, [1], "guia")
    assert response.status_code == 403, response.text


def test_req_02_ac1_genera_guia_estructurada(client):
    _, token, _, note = ready_student(client)
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["kind"] == "guia"
    assert "sections" in body["payload"]


def test_req_02_ac2_revision_antes_guardar(client):
    _, token, _, note = ready_student(client)
    body = generate(client, token, [note["id"]], "guia").json()
    review = client.get(f"{REPASO_API}/material/{body['id']}", headers=auth(token))
    assert review.status_code == 200, review.text
    assert review.json()["status"] == "en_revision"
    assert review.json()["saved_at"] is None


def test_req_02_ac3_texto_insuficiente_422(client):
    _, token, _, _note = ready_student(client)
    _subject, short_note = seed_subject_note(
        client, token, name="Corta", content=SHORT_CONTENT
    )
    response = generate(client, token, [short_note["id"]], "guia")
    assert response.status_code == 422, response.text
    assert "insuficiente" in response.json()["detail"].lower()


def test_req_02_ac4_clave_invalida_409(client):
    _, token, _, note = ready_student(client)
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 409, response.text
    assert "clave de DeepSeek configurada" in response.json()["detail"]


def test_req_02_ac5_fallo_proveedor_502(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 502, response.text
    assert material_count("estudiante@example.com") == 0


def test_req_02_ac6_cuenta_pendiente_403(client):
    _, token = pending_student_session(client, "pendiente2@example.com")
    assert generate(client, token, [1], "guia").status_code == 403


def test_req_02_ac7_cuenta_cancelada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada2@example.com")
    assert generate(client, token, [1], "guia").status_code == 403


def test_req_02_ac8_cuenta_eliminada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada2@example.com")
    assert generate(client, token, [1], "guia").status_code == 403


def test_req_02_ac9_solo_apuntes_propios(client):
    admin, token, _, _ = ready_student(client)
    other_token = add_student(client, admin, "ajeno9@example.com")
    _, foreign_note = seed_subject_note(client, other_token, name="Historia")
    assert generate(client, token, [foreign_note["id"]], "guia").status_code == 403


def test_req_03_ac1_extrae_conceptos_clave(client):
    _, token, _, note = ready_student(client)
    response = generate(client, token, [note["id"]], "conceptos")
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["kind"] == "conceptos"
    assert isinstance(body["payload"]["concepts"], list)


def test_req_03_ac2_revision_antes_guardar(client):
    _, token, _, note = ready_student(client)
    body = generate(client, token, [note["id"]], "conceptos").json()
    review = client.get(
        f"{REPASO_API}/materiales/{body['id']}", headers=auth(token)
    )
    assert review.status_code == 200
    assert review.json()["status"] == "en_revision"


def test_req_03_ac3_texto_insuficiente_422(client):
    _, token, _, _ = ready_student(client)
    _, short_note = seed_subject_note(
        client, token, name="Breve", content=SHORT_CONTENT
    )
    assert generate(client, token, [short_note["id"]], "conceptos").status_code == 422


def test_req_03_ac4_clave_invalida_409(client):
    _, token, _, note = ready_student(client)
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    assert generate(client, token, [note["id"]], "conceptos").status_code == 409


def test_req_03_ac5_fallo_proveedor_502(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    assert generate(client, token, [note["id"]], "conceptos").status_code == 502


def test_req_03_ac6_cuenta_pendiente_403(client):
    _, token = pending_student_session(client, "pendiente3@example.com")
    assert generate(client, token, [1], "conceptos").status_code == 403


def test_req_03_ac7_cuenta_cancelada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada3@example.com")
    assert generate(client, token, [1], "conceptos").status_code == 403


def test_req_03_ac8_cuenta_eliminada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada3@example.com")
    assert generate(client, token, [1], "conceptos").status_code == 403


def test_req_03_ac9_solo_apuntes_propios(client):
    admin, token, _, _ = ready_student(client)
    other_token = add_student(client, admin, "ajeno39@example.com")
    _, foreign_note = seed_subject_note(client, other_token, name="Arte")
    assert (
        generate(client, token, [foreign_note["id"]], "conceptos").status_code == 403
    )


def test_req_04_ac1_genera_cuestionario(client):
    _, token, _, note = ready_student(client)
    response = generate(client, token, [note["id"]], "cuestionario")
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["kind"] == "cuestionario"
    assert isinstance(body["payload"]["questions"], list)


def test_req_04_ac2_revision_antes_guardar(client):
    _, token, _, note = ready_student(client)
    body = generate(client, token, [note["id"]], "cuestionario").json()
    review = client.get(f"{REPASO_API}/material/{body['id']}", headers=auth(token))
    assert review.status_code == 200
    assert review.json()["status"] == "en_revision"


def test_req_04_ac3_responde_sin_calificar(client):
    _, token, _, note = ready_student(client)
    body = generate(client, token, [note["id"]], "cuestionario").json()
    response = client.post(
        f"{REPASO_API}/materiales/{body['id']}/respuestas",
        json=[{"question_index": 0, "answer_text": "Mi respuesta"}],
        headers=auth(token),
    )
    assert response.status_code == 201, response.text
    answers = response.json()
    assert len(answers) == 1
    assert answers[0]["question_index"] == 0
    assert "score" not in answers[0]


def test_req_04_ac4_texto_insuficiente_422(client):
    _, token, _, _ = ready_student(client)
    _, short_note = seed_subject_note(
        client, token, name="Diminuta", content=SHORT_CONTENT
    )
    assert (
        generate(client, token, [short_note["id"]], "cuestionario").status_code == 422
    )


def test_req_04_ac5_clave_invalida_409(client):
    _, token, _, note = ready_student(client)
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    assert generate(client, token, [note["id"]], "cuestionario").status_code == 409


def test_req_04_ac6_fallo_proveedor_502(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    assert (
        generate(client, token, [note["id"]], "cuestionario").status_code == 502
    )


def test_req_04_ac7_cuenta_pendiente_403(client):
    _, token = pending_student_session(client, "pendiente4@example.com")
    assert generate(client, token, [1], "cuestionario").status_code == 403


def test_req_04_ac8_cuenta_cancelada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada4@example.com")
    assert generate(client, token, [1], "cuestionario").status_code == 403


def test_req_04_ac9_cuenta_eliminada_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada4@example.com")
    assert generate(client, token, [1], "cuestionario").status_code == 403


def test_req_04_ac10_solo_apuntes_propios(client):
    admin, token, _, _ = ready_student(client)
    other_token = add_student(client, admin, "ajeno40@example.com")
    _, foreign_note = seed_subject_note(client, other_token, name="Música")
    assert (
        generate(client, token, [foreign_note["id"]], "cuestionario").status_code
        == 403
    )


def test_req_04_respuestas_material_ajeno_403(client):
    admin, token, _, _note = ready_student(client)
    other_token = add_student(client, admin, "ajeno4r@example.com")
    register_key(client, other_token)
    _, other_note = seed_subject_note(client, other_token, name="Ajeno")
    other_body = generate(
        client, other_token, [other_note["id"]], "cuestionario"
    ).json()
    response = client.post(
        f"{REPASO_API}/materiales/{other_body['id']}/respuestas",
        json=[{"question_index": 0, "answer_text": "Intruso"}],
        headers=auth(token),
    )
    assert response.status_code == 403, response.text


def test_req_05_ac1_positive_generate_cards(client):
    _, token, _, note = ready_student(client)
    response = generate_cards(client, token, [note["id"]])
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["kind"] == "tarjetas"
    assert isinstance(body["payload"]["cards"], list)


def test_req_05_ac2_preview_before_save(client):
    _, token, _, note = ready_student(client)
    body = generate_cards(client, token, [note["id"]]).json()
    review = client.get(f"{REPASO_API}/material/{body['id']}", headers=auth(token))
    assert review.status_code == 200
    assert review.json()["status"] == "en_revision"


def test_req_05_ac3_list_cards(client):
    _, token, _, note = ready_student(client)
    body = generate_cards(client, token, [note["id"]]).json()
    listing = client.get(f"{REPASO_API}/tarjetas", headers=auth(token))
    assert listing.status_code == 200
    assert body["id"] in {item["id"] for item in listing.json()}


def test_req_05_ac4_insufficient_text_422(client):
    _, token, _, _ = ready_student(client)
    _, short_note = seed_subject_note(
        client, token, name="Escasa", content=SHORT_CONTENT
    )
    assert generate_cards(client, token, [short_note["id"]]).status_code == 422


def test_req_05_ac5_invalid_key_409(client):
    _, token, _, note = ready_student(client)
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    assert generate_cards(client, token, [note["id"]]).status_code == 409


def test_req_05_ac6_provider_failure_502(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    assert generate_cards(client, token, [note["id"]]).status_code == 502


def test_req_05_ac7_pending_account_403(client):
    _, token = pending_student_session(client, "pendiente5@example.com")
    assert generate_cards(client, token, [1]).status_code == 403


def test_req_05_ac8_cancelled_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada5@example.com")
    assert generate_cards(client, token, [1]).status_code == 403


def test_req_05_ac9_deleted_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada5@example.com")
    assert generate_cards(client, token, [1]).status_code == 403


def test_req_05_ac10_foreign_notes_rejected(client):
    admin, token, _, _ = ready_student(client)
    other_token = add_student(client, admin, "ajeno50@example.com")
    _, foreign_note = seed_subject_note(client, other_token, name="Ajeno5")
    response = generate_cards(client, token, [foreign_note["id"]])
    assert response.status_code in (403, 422)


def test_req_09_ac1_sin_clave_409_sin_material(client):
    _, token, _subject, note = ready_student(client)
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 409, response.text
    assert "No hay una clave de DeepSeek configurada" in response.json()["detail"]
    assert material_count("estudiante@example.com") == 0


def test_req_09_ac2_clave_invalida_422_sin_material(client):
    _, token, _subject, note = ready_student(client)
    set_credential_status("estudiante@example.com", "invalida")
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 422, response.text
    assert "no es aceptada" in response.json()["detail"]
    assert material_count("estudiante@example.com") == 0


def test_req_09_ac3_fallo_proveedor_502_sin_material(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 502, response.text
    assert "Reintenta" in response.json()["detail"]
    assert material_count("estudiante@example.com") == 0


def test_req_09_ac4_texto_insuficiente_422_sin_material(client):
    _, token, _, _ = ready_student(client)
    _, short_note = seed_subject_note(
        client, token, name="Insuficiente", content=SHORT_CONTENT
    )
    response = generate(client, token, [short_note["id"]], "guia")
    assert response.status_code == 422, response.text
    detail = response.json()["detail"].lower()
    assert "insuficiente" in detail
    assert "más contenido" in detail or "mas contenido" in detail


def test_req_09_ac5_aviso_no_expone_clave(client, monkeypatch):
    _, token = bootstrap(client, "secreto@example.com")
    register_key(client, token, SECRET_KEY)
    _subject, note = seed_subject_note(client, token, name="Secreta")
    _patch_provider_failure(monkeypatch)
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 502
    assert SECRET_KEY not in response.text
    assert "SUPERSECRET" not in response.text


def test_req_09_ac6_fallo_no_completa_generacion(client, monkeypatch):
    _, token, _, note = ready_student(client)
    _patch_provider_failure(monkeypatch)
    before = material_count("estudiante@example.com")
    assert generate(client, token, [note["id"]], "guia").status_code == 502
    assert material_count("estudiante@example.com") == before


def test_req_09_401_sin_sesion(client):
    response = client.get(f"{REPASO_API}/apuntes-disponibles")
    assert response.status_code == 401
    create = client.post(
        f"{REPASO_API}/generar", json={"note_ids": [1], "kind": "guia"}
    )
    assert create.status_code == 401


def test_req_09_403_cuenta_pendiente(client):
    _, token = pending_student_session(client, "pendiente9@example.com")
    assert generate(client, token, [1], "guia").status_code == 403


def test_req_11_ac1_generacion_usa_clave_sin_exponerla(client):
    _, token = bootstrap(client, "clave1@example.com")
    register_key(client, token, SECRET_KEY)
    _, note = seed_subject_note(client, token, name="Clave1")
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 201
    assert SECRET_KEY not in response.text
    assert "SUPERSECRET" not in response.text


def test_req_11_ac2_confirmacion_sin_clave(client):
    _, token = bootstrap(client, "clave2@example.com")
    register_key(client, token, SECRET_KEY)
    _, note = seed_subject_note(client, token, name="Clave2")
    body = generate(client, token, [note["id"]], "guia").json()
    assert "api_key" not in body
    assert "key" not in {key for key in body if key != "kind"}
    assert SECRET_KEY not in str(body)


def test_req_11_ac2_material_sin_clave(client):
    _, token = bootstrap(client, "clave3@example.com")
    register_key(client, token, SECRET_KEY)
    _, note = seed_subject_note(client, token, name="Clave3")
    body = generate(client, token, [note["id"]], "guia").json()
    response = client.get(
        f"{REPASO_API}/materiales/{body['id']}", headers=auth(token)
    )
    assert response.status_code == 200
    assert SECRET_KEY not in response.text


def test_req_11_ac3_aviso_clave_invalida_sin_clave(client):
    _, token = bootstrap(client, "clave4@example.com")
    register_key(client, token, SECRET_KEY)
    _, note = seed_subject_note(client, token, name="Clave4")
    set_credential_status("clave4@example.com", "invalida")
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 422
    assert SECRET_KEY not in response.text


def test_req_11_ac3_aviso_sin_clave_configurada_sin_clave(client):
    _, token, _, note = ready_student(client, "clave5@example.com")
    client.delete("/api/conexi_n_de_la_clave_de_deepseek/clave", headers=auth(token))
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 409
    assert SECRET_KEY not in response.text


def test_req_11_ac4_respuestas_y_logs_sin_clave(client, caplog):
    caplog.set_level(logging.INFO)
    _, token = bootstrap(client, "clave6@example.com")
    register_key(client, token, SECRET_KEY)
    _, note = seed_subject_note(client, token, name="Clave6")
    response = generate(client, token, [note["id"]], "guia")
    assert response.status_code == 201
    assert SECRET_KEY not in response.text
    assert SECRET_KEY not in caplog.text
    assert "SUPERSECRET" not in caplog.text
