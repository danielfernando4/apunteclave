"""Tests de revisión, guardado, eliminación y privacidad del material de repaso."""

from __future__ import annotations

import sqlalchemy as sa

from backend.database import SessionLocal
from backend.generaci_n_de_material_de_repaso_con_ia.models import (
    ReviewMaterialSource,
)
from tests.content_helpers import (
    cancelled_session,
    deleted_session,
)
from tests.helpers import auth, get_user, setup_admin
from tests.repaso_helpers import (
    REPASO_API,
    add_student,
    bootstrap,
    generate,
    pending_student_session,
    register_key,
    seed_subject_note,
)


def _seed_material(client, token: str, name: str, kind: str = "guia"):
    subject, note = seed_subject_note(client, token, name=name)
    response = generate(client, token, [note["id"]], kind)
    assert response.status_code == 201, response.text
    return subject, note, response.json()


def _two_students(client):
    admin, token_a = bootstrap(client, "autor@example.com")
    token_b = add_student(client, admin, "ajeno@example.com")
    register_key(client, token_a)
    register_key(client, token_b)
    return admin, token_a, token_b


def test_req_06_ac1_preview_available(client):
    _, token = bootstrap(client, "rev1@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Rev1")
    response = client.get(
        f"{REPASO_API}/material/{material['id']}", headers=auth(token)
    )
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "en_revision"


def test_req_06_ac2_review_persists_until_decision(client):
    _, token = bootstrap(client, "rev2@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Rev2")
    first = client.get(
        f"{REPASO_API}/material/{material['id']}", headers=auth(token)
    )
    second = client.get(
        f"{REPASO_API}/material/{material['id']}", headers=auth(token)
    )
    assert first.status_code == 200 and second.status_code == 200
    assert second.json()["status"] == "en_revision"
    assert second.json()["saved_at"] is None


def test_req_06_ac3_discard_removes_material(client):
    _, token = bootstrap(client, "rev3@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Rev3")
    deleted = client.delete(
        f"{REPASO_API}/material/{material['id']}", headers=auth(token)
    )
    assert deleted.status_code == 204, deleted.text
    listing = client.get(f"{REPASO_API}/materiales", headers=auth(token))
    assert material["id"] not in {item["id"] for item in listing.json()}


def test_req_06_ac4_foreign_material_403(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_b = _seed_material(client, token_b, "Ajeno6")
    response = client.get(
        f"{REPASO_API}/material/{material_b['id']}", headers=auth(token_a)
    )
    assert response.status_code == 403, response.text


def test_req_06_ac5_pending_account_403(client):
    _, token = pending_student_session(client, "pendiente6@example.com")
    response = client.get(f"{REPASO_API}/material/1", headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac6_cancelled_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada6@example.com")
    response = client.get(f"{REPASO_API}/material/1", headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac7_deleted_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada6@example.com")
    response = client.get(f"{REPASO_API}/material/1", headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac8_owner_only_review(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_a = _seed_material(client, token_a, "Propio6")
    foreign = client.get(
        f"{REPASO_API}/material/{material_a['id']}", headers=auth(token_b)
    )
    assert foreign.status_code == 403


def test_req_07_ac1_save_material_positive(client):
    _, token = bootstrap(client, "save1@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Save1")
    response = client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "guardado"
    assert body["saved_at"] is not None


def test_req_07_ac2_save_confirmation(client):
    _, token = bootstrap(client, "save2@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Save2")
    response = client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    assert response.status_code == 200
    assert response.json()["status"] == "guardado"


def test_req_07_ac3_foreign_material_403(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_b = _seed_material(client, token_b, "Ajeno7")
    response = client.post(
        f"{REPASO_API}/material/{material_b['id']}/guardar", headers=auth(token_a)
    )
    assert response.status_code == 403, response.text
    check = client.get(
        f"{REPASO_API}/material/{material_b['id']}", headers=auth(token_b)
    )
    assert check.json()["status"] == "en_revision"


def test_req_07_ac4_pending_account_403(client):
    _, token = pending_student_session(client, "pendiente7@example.com")
    response = client.post(
        f"{REPASO_API}/material/1/guardar", headers=auth(token)
    )
    assert response.status_code == 403


def test_req_07_ac5_cancelled_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada7@example.com")
    response = client.post(
        f"{REPASO_API}/material/1/guardar", headers=auth(token)
    )
    assert response.status_code == 403


def test_req_07_ac6_deleted_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada7@example.com")
    response = client.post(
        f"{REPASO_API}/material/1/guardar", headers=auth(token)
    )
    assert response.status_code == 403


def test_req_07_ac7_saved_material_listed(client):
    _, token = bootstrap(client, "save7@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Save7")
    client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    listing = client.get(f"{REPASO_API}/material", headers=auth(token))
    assert listing.status_code == 200
    assert material["id"] in {item["id"] for item in listing.json()}


def test_req_07_ac8_isolation_between_accounts(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_a = _seed_material(client, token_a, "IsoA")
    _, _, material_b = _seed_material(client, token_b, "IsoB")
    client.post(
        f"{REPASO_API}/material/{material_a['id']}/guardar", headers=auth(token_a)
    )
    client.post(
        f"{REPASO_API}/material/{material_b['id']}/guardar", headers=auth(token_b)
    )
    listing_a = client.get(f"{REPASO_API}/material", headers=auth(token_a))
    ids = {item["id"] for item in listing_a.json()}
    assert material_a["id"] in ids
    assert material_b["id"] not in ids


def test_req_07_duplicate_save_409(client):
    _, token = bootstrap(client, "save9@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Save9")
    first = client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    second = client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    assert first.status_code == 200
    assert second.status_code == 409, second.text


def test_req_08_ac1_delete_own_material_positive(client):
    _, token = bootstrap(client, "del1@example.com")
    register_key(client, token)
    _, _, material = _seed_material(client, token, "Del1")
    client.post(
        f"{REPASO_API}/material/{material['id']}/guardar", headers=auth(token)
    )
    response = client.delete(
        f"{REPASO_API}/materiales/{material['id']}", headers=auth(token)
    )
    assert response.status_code == 204, response.text
    missing = client.get(
        f"{REPASO_API}/materiales/{material['id']}", headers=auth(token)
    )
    assert missing.status_code == 404


def test_req_08_ac2_foreign_material_403(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_b = _seed_material(client, token_b, "Ajeno8")
    response = client.delete(
        f"{REPASO_API}/materiales/{material_b['id']}", headers=auth(token_a)
    )
    assert response.status_code == 403, response.text
    still = client.get(
        f"{REPASO_API}/materiales/{material_b['id']}", headers=auth(token_b)
    )
    assert still.status_code == 200


def test_req_08_ac3_missing_material_404(client):
    _, token = bootstrap(client, "del3@example.com")
    register_key(client, token)
    response = client.delete(
        f"{REPASO_API}/materiales/999999", headers=auth(token)
    )
    assert response.status_code == 404


def test_req_08_ac4_pending_account_403(client):
    _, token = pending_student_session(client, "pendiente8@example.com")
    response = client.delete(f"{REPASO_API}/materiales/1", headers=auth(token))
    assert response.status_code == 403


def test_req_08_ac5_cancelled_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada8@example.com")
    response = client.delete(f"{REPASO_API}/materiales/1", headers=auth(token))
    assert response.status_code == 403


def test_req_08_ac6_deleted_account_403(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada8@example.com")
    response = client.delete(f"{REPASO_API}/materiales/1", headers=auth(token))
    assert response.status_code == 403


def test_req_08_ac7_notes_untouched_after_delete(client):
    _, token = bootstrap(client, "del7@example.com")
    register_key(client, token)
    _, note, material = _seed_material(client, token, "Del7")
    client.delete(
        f"{REPASO_API}/materiales/{material['id']}", headers=auth(token)
    )
    note_response = client.get(
        f"/api/materias_y_apuntes_de_estudio/apuntes/{note['id']}",
        headers=auth(token),
    )
    assert note_response.status_code == 200, note_response.text
    assert note_response.json()["content"] == note["content"]


def test_req_10_ac1_401_sin_sesion(client):
    assert client.get(f"{REPASO_API}/materiales").status_code == 401
    assert client.get(f"{REPASO_API}/material").status_code == 401


def test_req_10_ac2_403_cuenta_pendiente(client):
    _, token = pending_student_session(client, "pendiente10@example.com")
    assert client.get(f"{REPASO_API}/materiales", headers=auth(token)).status_code == 403


def test_req_10_ac2_403_cuenta_cancelada(client):
    admin = setup_admin(client)["access_token"]
    _, token = cancelled_session(client, admin, "cancelada10@example.com")
    assert client.get(f"{REPASO_API}/materiales", headers=auth(token)).status_code == 403


def test_req_10_ac2_403_cuenta_eliminada(client):
    admin = setup_admin(client)["access_token"]
    _, token = deleted_session(client, admin, "eliminada10@example.com")
    assert client.get(f"{REPASO_API}/materiales", headers=auth(token)).status_code == 403


def test_req_10_ac3_lista_solo_propio(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_a = _seed_material(client, token_a, "PropioA")
    _, _, material_b = _seed_material(client, token_b, "PropioB")
    listing = client.get(f"{REPASO_API}/materiales", headers=auth(token_a))
    assert listing.status_code == 200
    ids = {item["id"] for item in listing.json()}
    assert material_a["id"] in ids
    assert material_b["id"] not in ids


def test_req_10_ac4_403_material_ajeno_get(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_b = _seed_material(client, token_b, "AjenoG")
    response = client.get(
        f"{REPASO_API}/materiales/{material_b['id']}", headers=auth(token_a)
    )
    assert response.status_code == 403, response.text


def test_req_10_ac4_403_material_ajeno_delete(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_b = _seed_material(client, token_b, "AjenoD")
    response = client.delete(
        f"{REPASO_API}/materiales/{material_b['id']}", headers=auth(token_a)
    )
    assert response.status_code == 403, response.text


def test_req_10_ac4_403_guardar_apuntes_ajenos(client):
    _, token_a, token_b = _two_students(client)
    _, _, material_a = _seed_material(client, token_a, "PropioGA")
    _, foreign_note = seed_subject_note(client, token_b, name="AjenoGA")
    response = client.post(
        f"{REPASO_API}/materiales",
        json={
            "material_id": material_a["id"],
            "source_note_ids": [foreign_note["id"]],
        },
        headers=auth(token_a),
    )
    assert response.status_code == 403, response.text
    check = client.get(
        f"{REPASO_API}/materiales/{material_a['id']}", headers=auth(token_a)
    )
    assert check.json()["status"] == "en_revision"


def test_req_10_ac5_vinculo_materia_apuntes(client):
    _, token = bootstrap(client, "vinculo@example.com")
    register_key(client, token)
    subject, note, material = _seed_material(client, token, "Vinculo")
    assert material["subject_id"] == subject["id"]
    assert material["source_note_ids"] == [note["id"]]
    user = get_user("vinculo@example.com")
    with SessionLocal() as db:
        sources = list(
            db.execute(
                sa.select(ReviewMaterialSource).where(
                    ReviewMaterialSource.material_id == material["id"]
                )
            )
            .scalars()
            .all()
        )
    assert [source.note_id for source in sources] == [note["id"]]
    assert user is not None


def test_req_10_ac6_404_material_propio_inexistente(client):
    _, token = bootstrap(client, "missing@example.com")
    register_key(client, token)
    response = client.get(
        f"{REPASO_API}/materiales/999999", headers=auth(token)
    )
    assert response.status_code == 404
