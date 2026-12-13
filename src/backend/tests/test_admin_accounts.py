from __future__ import annotations

from tests.helpers import (
    API,
    add_space_item,
    auth,
    create_approved_student,
    get_space_items,
    get_user,
    login,
    login_token,
    register_student,
    setup_admin,
)


def _admin_token(client) -> str:
    return setup_admin(client)["access_token"]


def test_req_07_ac1_admin_lists_accounts_with_status(client):
    admin_token = _admin_token(client)
    register_student(client, email="listado@example.com")
    response = client.get(f"{API}/admin/cuentas", headers=auth(admin_token))
    assert response.status_code == 200
    accounts = response.json()
    assert any(
        account["email"] == "listado@example.com"
        and account["status"] == "pending"
        for account in accounts
    )


def test_req_07_ac2_approve_pending_enables_access(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="aprobar@example.com")
    approved = client.post(
        f"{API}/admin/cuentas/{account['id']}/aprobar", headers=auth(admin_token)
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    token = login_token(client, "aprobar@example.com")
    space = client.get(f"{API}/espacio", headers=auth(token))
    assert space.status_code == 200


def test_req_07_ac3_approve_non_pending_409(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="yaaprobado@example.com"
    )
    response = client.post(
        f"{API}/admin/cuentas/{account['id']}/aprobar", headers=auth(admin_token)
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "La cuenta no es aprobable en su estado actual"


def test_req_07_ac4_pending_remains_blocked(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="bloqueado@example.com")
    response = login(client, "bloqueado@example.com", "Estudio2024")
    assert response.status_code == 403
    detail = client.get(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert detail.json()["status"] == "pending"


def test_req_07_ac5_status_change_audited(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="auditado@example.com")
    client.post(
        f"{API}/admin/cuentas/{account['id']}/aprobar", headers=auth(admin_token)
    )
    detail = client.get(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert detail.status_code == 200
    history = detail.json()["status_history"]
    assert any(
        entry["previous_status"] == "pending" and entry["new_status"] == "approved"
        for entry in history
    )


def test_req_07_approve_nonexistent_404(client):
    admin_token = _admin_token(client)
    response = client.post(
        f"{API}/admin/cuentas/999999/aprobar", headers=auth(admin_token)
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La cuenta no fue encontrada"


def test_req_07_student_forbidden_403(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="estudiante-intruso@example.com")
    create_approved_student(
        client, admin_token, email="estudiante-normal@example.com"
    )
    student_token = login_token(client, "estudiante-normal@example.com")
    response = client.post(
        f"{API}/admin/cuentas/{account['id']}/aprobar", headers=auth(student_token)
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"


def test_req_08_ac1_cancel_revokes_access(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="cancelar-acceso@example.com"
    )
    student_token = login_token(client, "cancelar-acceso@example.com")
    response = client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    space = client.get(f"{API}/espacio", headers=auth(student_token))
    assert space.status_code == 403


def test_req_08_ac2_cancelled_login_forbidden(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="cancelar-login@example.com"
    )
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    response = login(client, "cancelar-login@example.com", "Estudio2024")
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_08_ac3_cancel_non_cancellable_409(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="cancelar-doble@example.com"
    )
    first = client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    assert first.status_code == 200
    second = client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    assert second.status_code == 409
    assert second.json()["detail"] == "La cuenta no es cancelable en su estado actual"


def test_req_08_ac4_cancelled_space_blocked(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="cancelar-espacio@example.com"
    )
    student_token = login_token(client, "cancelar-espacio@example.com")
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    response = client.get(f"{API}/espacio", headers=auth(student_token))
    assert response.status_code == 403


def test_req_08_ac5_cancelled_status_in_history(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="cancelar-historial@example.com"
    )
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(admin_token)
    )
    detail = client.get(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    history = detail.json()["status_history"]
    assert any(entry["new_status"] == "cancelled" for entry in history)


def test_req_08_cancel_nonexistent_404(client):
    admin_token = _admin_token(client)
    response = client.post(
        f"{API}/admin/cuentas/999999/cancelar", headers=auth(admin_token)
    )
    assert response.status_code == 404


def test_req_08_student_forbidden_403(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="cancelar-objetivo@example.com")
    create_approved_student(client, admin_token, email="cancelar-actor@example.com")
    student_token = login_token(client, "cancelar-actor@example.com")
    response = client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar", headers=auth(student_token)
    )
    assert response.status_code == 403


def test_req_09_ac1_delete_sets_eliminada(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar@example.com"
    )
    response = client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert response.status_code == 200
    assert response.json()["status"] == "deleted"
    stored = get_user("eliminar@example.com")
    assert stored is not None
    assert stored.status == "deleted"


def test_req_09_ac2_delete_revokes_access(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-acceso@example.com"
    )
    student_token = login_token(client, "eliminar-acceso@example.com")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    space = client.get(f"{API}/espacio", headers=auth(student_token))
    assert space.status_code == 403
    relogin = login(client, "eliminar-acceso@example.com", "Estudio2024")
    assert relogin.status_code == 403


def test_req_09_ac3_delete_removes_content(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-contenido@example.com"
    )
    add_space_item(account["id"], "Contenido a retirar")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    items = get_space_items(account["id"])
    assert items
    assert all(item.deleted_at is not None for item in items)


def test_req_09_ac4_login_eliminada_forbidden(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-login@example.com"
    )
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    response = login(client, "eliminar-login@example.com", "Estudio2024")
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_09_ac5_protected_endpoint_eliminada_forbidden(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-protegido@example.com"
    )
    student_token = login_token(client, "eliminar-protegido@example.com")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    response = client.get(f"{API}/perfil", headers=auth(student_token))
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_09_ac6_delete_already_eliminada_conflict(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-doble@example.com"
    )
    first = client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert first.status_code == 200
    second = client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert second.status_code == 409
    assert second.json()["detail"] == "La cuenta ya fue eliminada"


def test_req_09_ac7_espacio_bloqueado_eliminada(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-espacio@example.com"
    )
    student_token = login_token(client, "eliminar-espacio@example.com")
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    response = client.get(f"{API}/espacio", headers=auth(student_token))
    assert response.status_code == 403


def test_req_09_ac8_estado_eliminada_persistido(client):
    admin_token = _admin_token(client)
    account = create_approved_student(
        client, admin_token, email="eliminar-persistido@example.com"
    )
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    detail = client.get(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin_token)
    )
    assert detail.status_code == 200
    assert detail.json()["status"] == "deleted"
    assert detail.json()["deleted_at"] is not None


def test_req_09_delete_not_found_404(client):
    admin_token = _admin_token(client)
    response = client.delete(
        f"{API}/admin/cuentas/999999", headers=auth(admin_token)
    )
    assert response.status_code == 404


def test_req_09_delete_forbidden_non_admin_403(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="eliminar-objetivo@example.com")
    create_approved_student(client, admin_token, email="eliminar-actor@example.com")
    student_token = login_token(client, "eliminar-actor@example.com")
    response = client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(student_token)
    )
    assert response.status_code == 403


def test_req_09_delete_unauthenticated_401(client):
    response = client.delete(f"{API}/admin/cuentas/1")
    assert response.status_code == 401
    assert response.json()["detail"] == "No autenticado"


def test_req_10_ac1_list_shows_estado(client):
    admin_token = _admin_token(client)
    register_student(client, email="estado@example.com")
    accounts = client.get(
        f"{API}/admin/cuentas", headers=auth(admin_token)
    ).json()
    match = next(account for account in accounts if account["email"] == "estado@example.com")
    assert match["status"] == "pending"


def test_req_10_ac2_list_all_estados(client):
    admin_token = _admin_token(client)
    register_student(client, email="estado-pendiente@example.com")
    approved = create_approved_student(
        client, admin_token, email="estado-aprobada@example.com"
    )
    cancelled = create_approved_student(
        client, admin_token, email="estado-cancelada@example.com"
    )
    deleted = create_approved_student(
        client, admin_token, email="estado-eliminada@example.com"
    )
    client.post(
        f"{API}/admin/cuentas/{cancelled['id']}/cancelar", headers=auth(admin_token)
    )
    client.delete(
        f"{API}/admin/cuentas/{deleted['id']}", headers=auth(admin_token)
    )
    accounts = {
        account["email"]: account["status"]
        for account in client.get(
            f"{API}/admin/cuentas", headers=auth(admin_token)
        ).json()
    }
    assert accounts["estado-pendiente@example.com"] == "pending"
    assert accounts["estado-aprobada@example.com"] == "approved"
    assert accounts["estado-cancelada@example.com"] == "cancelled"
    assert accounts["estado-eliminada@example.com"] == "deleted"
    assert approved["status"] == "approved"


def test_req_10_ac3_get_not_found_404(client):
    admin_token = _admin_token(client)
    response = client.get(
        f"{API}/admin/cuentas/999999", headers=auth(admin_token)
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La cuenta no fue encontrada"


def test_req_10_ac4_list_forbidden_non_admin_403(client):
    admin_token = _admin_token(client)
    create_approved_student(
        client, admin_token, email="consulta-estudiante@example.com"
    )
    student_token = login_token(client, "consulta-estudiante@example.com")
    response = client.get(f"{API}/admin/cuentas", headers=auth(student_token))
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"


def test_req_10_ac4_list_unauthenticated_401(client):
    response = client.get(f"{API}/admin/cuentas")
    assert response.status_code == 401


def test_req_10_ac5_list_reflects_latest_estado(client):
    admin_token = _admin_token(client)
    account = register_student(client, email="masreciente@example.com")
    before = client.get(f"{API}/admin/cuentas", headers=auth(admin_token)).json()
    assert next(a for a in before if a["id"] == account["id"])["status"] == "pending"
    client.post(
        f"{API}/admin/cuentas/{account['id']}/aprobar", headers=auth(admin_token)
    )
    after = client.get(f"{API}/admin/cuentas", headers=auth(admin_token)).json()
    assert next(a for a in after if a["id"] == account["id"])["status"] == "approved"


def test_req_10_forbidden_before_not_found(client):
    admin_token = _admin_token(client)
    create_approved_student(
        client, admin_token, email="consulta-antes404@example.com"
    )
    student_token = login_token(client, "consulta-antes404@example.com")
    response = client.get(
        f"{API}/admin/cuentas/999999", headers=auth(student_token)
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"
