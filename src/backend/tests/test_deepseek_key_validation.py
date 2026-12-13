"""Tests de validación y reemplazo de la clave de DeepSeek (REQ-02, REQ-04)."""

from __future__ import annotations

from backend.conexi_n_de_la_clave_de_deepseek import services as deepseek_services
from tests.content_helpers import (
    admin_token,
    approved_student,
    cancelled_session,
    deleted_session,
    pending_session,
)
from tests.deepseek_helpers import (
    DEEPSEEK_API,
    REPLACED_KEY,
    SAMPLE_KEY,
    count_credentials,
    credential_of,
    register_key,
    user_id_for,
    validation_logs,
)
from tests.helpers import auth

EMAIL_A = "deepseek-validacion@example.com"
EMAIL_B = "deepseek-reemplazo-ajeno@example.com"


def _configured_student(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    return student


def test_req_02_ac1_validate_positive(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "activa"
    assert "activa" in body["message"].lower()


def test_req_02_ac2_success_marks_active(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    assert credential.status == "activa"
    assert credential.last_validated_at is not None


def test_req_02_ac3_invalid_marks_invalid(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "invalida"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    assert response.status_code == 200
    assert response.json()["status"] == "invalida"
    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    assert credential.status == "invalida"


def test_req_02_ac4_no_key_404(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    assert response.status_code == 404
    assert response.json()["detail"] == deepseek_services.MSG_NO_KEY


def test_req_02_ac5_provider_error_preserves_state(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))

    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "error_comunicacion"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    assert response.status_code == 502
    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    assert credential.status == "activa"
    results = [log.result for log in validation_logs(credential.id)]
    assert "error_comunicacion" in results


def test_req_02_ac6_pending_account_403(client, monkeypatch):
    admin_token(client)
    account, pending_token = pending_session(client, "ds-validar-pendiente@example.com")
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(pending_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_02_ac7_cancelled_account_403(client, monkeypatch):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "ds-validar-cancelada@example.com"
    )
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(cancelled_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_02_ac8_deleted_account_403(client, monkeypatch):
    token = admin_token(client)
    account, deleted_token = deleted_session(
        client, token, "ds-validar-eliminada@example.com"
    )
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    response = client.post(f"{DEEPSEEK_API}/validar", headers=auth(deleted_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_02_ac9_validation_log_persisted(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    logs = validation_logs(credential.id)
    assert len(logs) == 1
    assert logs[0].result == "valida"


def test_req_04_ac1_replace_positive(client):
    student = _configured_student(client)
    response = client.put(
        f"{DEEPSEEK_API}/clave", json={"api_key": REPLACED_KEY}, headers=auth(student)
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "pendiente_validacion"
    assert body["key_fingerprint"] == "9876"
    assert "reemplazada" in body["message"].lower()


def test_req_04_ac3_key_not_returned_plain(client):
    student = _configured_student(client)
    body = client.put(
        f"{DEEPSEEK_API}/clave", json={"api_key": REPLACED_KEY}, headers=auth(student)
    ).json()
    assert REPLACED_KEY not in str(body)
    estado = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student)).json()
    assert REPLACED_KEY not in str(estado)


def test_req_04_ac4_status_pending_after_replace(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    response = client.put(
        f"{DEEPSEEK_API}/clave", json={"api_key": REPLACED_KEY}, headers=auth(student)
    )
    assert response.status_code == 200
    assert response.json()["status"] == "pendiente_validacion"
    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    assert credential.status == "pendiente_validacion"
    assert credential.last_validated_at is None


def test_req_04_ac5_empty_key_422(client):
    student = _configured_student(client)
    response = client.put(
        f"{DEEPSEEK_API}/clave", json={"api_key": "  "}, headers=auth(student)
    )
    assert response.status_code == 422
    assert "La clave es obligatoria" in str(response.json())


def test_req_04_ac6_no_key_404(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.put(
        f"{DEEPSEEK_API}/clave", json={"api_key": REPLACED_KEY}, headers=auth(student)
    )
    assert response.status_code == 404
    assert response.json()["detail"] == deepseek_services.MSG_NO_KEY


def test_req_04_ac7_foreign_user_403(client):
    token = admin_token(client)
    approved_student(client, token, EMAIL_A)
    other = approved_student(client, token, EMAIL_B)
    response = client.put(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": REPLACED_KEY, "user_id": user_id_for(EMAIL_A)},
        headers=auth(other),
    )
    assert response.status_code == 403
    assert count_credentials(user_id_for(EMAIL_B)) == 0


def test_req_04_ac8_pending_account_403(client):
    admin_token(client)
    account, pending_token = pending_session(client, "ds-reemplazo-pendiente@example.com")
    response = client.put(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": REPLACED_KEY},
        headers=auth(pending_token),
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_04_ac9_cancelled_account_403(client):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "ds-reemplazo-cancelada@example.com"
    )
    response = client.put(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": REPLACED_KEY},
        headers=auth(cancelled_token),
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_04_ac10_deleted_account_403(client):
    token = admin_token(client)
    account, deleted_token = deleted_session(
        client, token, "ds-reemplazo-eliminada@example.com"
    )
    response = client.put(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": REPLACED_KEY},
        headers=auth(deleted_token),
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_04_ac11_single_key_invariant(client):
    student = _configured_student(client)
    for _ in range(3):
        response = client.put(
            f"{DEEPSEEK_API}/clave",
            json={"api_key": REPLACED_KEY},
            headers=auth(student),
        )
        assert response.status_code == 200
    assert count_credentials(user_id_for(EMAIL_A)) == 1
    assert SAMPLE_KEY not in str(
        client.get(f"{DEEPSEEK_API}/estado", headers=auth(student)).json()
    )
