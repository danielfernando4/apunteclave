from __future__ import annotations

from tests.helpers import (
    API,
    add_space_item,
    auth,
    create_approved_student,
    login_token,
    make_manual_session,
    register_student,
    setup_admin,
)

PROFILE_PAYLOAD = {
    "full_name": "Estudiante Actualizado",
    "education_level": "Universidad",
    "subjects": ["Física", "Química"],
}


def test_req_04_ac1_logout_revokes_session(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="logout@example.com")
    token = login_token(client, "logout@example.com")
    logout = client.post(f"{API}/auth/logout", headers=auth(token))
    assert logout.status_code == 204
    me = client.get(f"{API}/me", headers=auth(token))
    assert me.status_code == 401


def test_req_04_ac2_no_access_after_logout(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="sinacceso@example.com")
    token = login_token(client, "sinacceso@example.com")
    client.post(f"{API}/auth/logout", headers=auth(token))
    client.cookies.clear()
    space = client.get(f"{API}/espacio", headers=auth(token))
    assert space.status_code == 401
    assert space.json()["detail"] == "No autenticado"


def test_req_04_ac3_protected_requires_reauth(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="reauth@example.com")
    token = login_token(client, "reauth@example.com")
    client.post(f"{API}/auth/logout", headers=auth(token))
    first = client.get(f"{API}/perfil", headers=auth(token))
    assert first.status_code == 401
    new_token = login_token(client, "reauth@example.com")
    second = client.get(f"{API}/perfil", headers=auth(new_token))
    assert second.status_code == 200


def test_req_04_ac4_token_reuse_401(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="reuso@example.com")
    token = login_token(client, "reuso@example.com")
    client.post(f"{API}/auth/logout", headers=auth(token))
    reuse = client.get(f"{API}/espacio", headers=auth(token))
    assert reuse.status_code == 401


def test_req_04_logout_without_session_401(client):
    response = client.post(f"{API}/auth/logout")
    assert response.status_code == 401
    assert response.json()["detail"] == "No autenticado"


def test_req_05_ac1_unauthenticated_denied(client):
    response = client.get(f"{API}/espacio")
    assert response.status_code == 401


def test_req_05_ac2_pending_denied(client):
    setup_admin(client)
    account = register_student(client, email="pendiente-espacio@example.com")
    token = make_manual_session(account["id"], "pending-space-token")
    response = client.get(f"{API}/espacio", headers=auth(token))
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta está pendiente de aprobación"


def test_req_05_ac3_cancelled_denied(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="cancelado-espacio@example.com"
    )
    token = login_token(client, "cancelado-espacio@example.com")
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar",
        headers=auth(admin["access_token"]),
    )
    response = client.get(f"{API}/espacio", headers=auth(token))
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_05_ac4_deleted_denied(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="eliminado-espacio@example.com"
    )
    token = login_token(client, "eliminado-espacio@example.com")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin["access_token"])
    )
    response = client.get(f"{API}/espacio", headers=auth(token))
    assert response.status_code == 403


def test_req_05_ac5_approved_sees_own_content_only(client):
    admin = setup_admin(client)
    first = create_approved_student(
        client, admin["access_token"], email="espacio1@example.com"
    )
    second = create_approved_student(
        client, admin["access_token"], email="espacio2@example.com"
    )
    add_space_item(first["id"], "Apunte propio uno")
    add_space_item(first["id"], "Apunte propio dos")
    add_space_item(second["id"], "Apunte ajeno")
    token = login_token(client, "espacio1@example.com")
    response = client.get(f"{API}/espacio", headers=auth(token))
    assert response.status_code == 200
    titles = [item["title"] for item in response.json()["items"]]
    assert titles == ["Apunte propio uno", "Apunte propio dos"]


def test_req_05_ac6_foreign_space_forbidden(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="propio@example.com")
    foreign = create_approved_student(
        client, admin["access_token"], email="ajeno@example.com"
    )
    token = login_token(client, "propio@example.com")
    response = client.get(f"{API}/espacio/{foreign['id']}", headers=auth(token))
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"


def test_req_05_ac7_auth_and_status_checked_before_access(client):
    unauthenticated = client.get(f"{API}/espacio")
    assert unauthenticated.status_code == 401
    admin = setup_admin(client)
    pending = register_student(client, email="revision@example.com")
    pending_token = make_manual_session(pending["id"], "revision-pending-token")
    denied = client.get(f"{API}/espacio", headers=auth(pending_token))
    assert denied.status_code == 403
    approved = create_approved_student(
        client, admin["access_token"], email="revision-ok@example.com"
    )
    approved_token = login_token(client, "revision-ok@example.com")
    allowed = client.get(f"{API}/espacio/{approved['id']}", headers=auth(approved_token))
    assert allowed.status_code == 200


def test_req_06_ac1_update_valid_profile(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="perfil@example.com")
    token = login_token(client, "perfil@example.com")
    response = client.put(f"{API}/perfil", json=PROFILE_PAYLOAD, headers=auth(token))
    assert response.status_code == 200
    body = response.json()
    assert body["full_name"] == PROFILE_PAYLOAD["full_name"]
    assert body["education_level"] == "Universidad"
    assert body["subjects"] == ["Física", "Química"]
    fetched = client.get(f"{API}/perfil", headers=auth(token))
    assert fetched.status_code == 200
    assert fetched.json()["full_name"] == PROFILE_PAYLOAD["full_name"]


def test_req_06_ac2_missing_required_fields_422(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="perfil422@example.com")
    token = login_token(client, "perfil422@example.com")
    response = client.put(
        f"{API}/perfil", json={"subjects": ["Historia"]}, headers=auth(token)
    )
    assert response.status_code == 422
    fields = {error["field"] for error in response.json()["detail"]}
    assert {"full_name", "education_level"} <= fields
    blank = client.put(
        f"{API}/perfil",
        json={"full_name": "  ", "education_level": "", "subjects": ["Historia"]},
        headers=auth(token),
    )
    assert blank.status_code == 422


def test_req_06_ac3_foreign_profile_forbidden(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="perfil-a@example.com")
    foreign = create_approved_student(
        client, admin["access_token"], email="perfil-b@example.com"
    )
    token = login_token(client, "perfil-a@example.com")
    response = client.put(
        f"{API}/perfil/{foreign['id']}", json=PROFILE_PAYLOAD, headers=auth(token)
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"


def test_req_06_ac4_pending_cannot_update(client):
    setup_admin(client)
    account = register_student(client, email="perfil-pendiente@example.com")
    token = make_manual_session(account["id"], "pending-profile-token")
    response = client.put(f"{API}/perfil", json=PROFILE_PAYLOAD, headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac5_cancelled_cannot_update(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="perfil-cancelado@example.com"
    )
    token = login_token(client, "perfil-cancelado@example.com")
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar",
        headers=auth(admin["access_token"]),
    )
    response = client.put(f"{API}/perfil", json=PROFILE_PAYLOAD, headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac6_deleted_cannot_update(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="perfil-eliminado@example.com"
    )
    token = login_token(client, "perfil-eliminado@example.com")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin["access_token"])
    )
    response = client.put(f"{API}/perfil", json=PROFILE_PAYLOAD, headers=auth(token))
    assert response.status_code == 403


def test_req_06_ac7_profile_persisted_per_account(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="cuenta1@example.com")
    create_approved_student(client, admin["access_token"], email="cuenta2@example.com")
    first_token = login_token(client, "cuenta1@example.com")
    second_token = login_token(client, "cuenta2@example.com")
    client.put(
        f"{API}/perfil",
        json={
            "full_name": "Cuenta Primera",
            "education_level": "Secundaria",
            "subjects": ["Matemáticas"],
        },
        headers=auth(first_token),
    )
    client.put(
        f"{API}/perfil",
        json={
            "full_name": "Cuenta Segunda",
            "education_level": "Universidad",
            "subjects": ["Historia"],
        },
        headers=auth(second_token),
    )
    first = client.get(f"{API}/perfil", headers=auth(first_token)).json()
    second = client.get(f"{API}/perfil", headers=auth(second_token)).json()
    assert first["full_name"] == "Cuenta Primera"
    assert first["education_level"] == "Secundaria"
    assert second["full_name"] == "Cuenta Segunda"
    assert second["education_level"] == "Universidad"
