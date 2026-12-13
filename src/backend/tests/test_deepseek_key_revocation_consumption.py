"""Tests de revocación y consumo de la clave de DeepSeek (REQ-05, REQ-06)."""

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
    SAMPLE_KEY,
    consumption_records,
    count_credentials,
    register_key,
    user_id_for,
)
from tests.helpers import auth

EMAIL_A = "deepseek-revocacion@example.com"
EMAIL_B = "deepseek-consumo-ajeno@example.com"


def _configured_student(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    return student


def _raise_provider(_key):
    raise deepseek_services.ProviderError("proveedor no disponible")


def test_req_05_ac1_revoke_own_key_204(client):
    student = _configured_student(client)
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(student))
    assert response.status_code == 204
    assert response.content == b""
    assert count_credentials(user_id_for(EMAIL_A)) == 0


def test_req_05_ac2_status_not_configured_after_revoke(client):
    student = _configured_student(client)
    client.delete(f"{DEEPSEEK_API}/clave", headers=auth(student))
    estado = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert estado.status_code == 200
    assert estado.json()["status"] == "no_configurada"
    assert estado.json()["configured"] is False


def test_req_05_ac3_confirmation_message(client):
    student = _configured_student(client)
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(student))
    assert response.status_code == 204
    assert response.content == b""
    assert response.headers["X-Revocation-Message"] == deepseek_services.MSG_REVOKED
    configured = client.get(f"{DEEPSEEK_API}/clave", headers=auth(student))
    assert configured.status_code == 200
    assert configured.json() == {"configured": False}


def test_req_05_ac4_revoke_without_key_404(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(student))
    assert response.status_code == 404
    assert response.json()["detail"] == deepseek_services.MSG_NO_KEY


def test_req_05_ac5_revoke_foreign_key_403(client):
    token = admin_token(client)
    first = approved_student(client, token, EMAIL_A)
    other = approved_student(client, token, EMAIL_B)
    register_key(client, first)
    response = client.delete(
        f"{DEEPSEEK_API}/clave",
        params={"user_id": user_id_for(EMAIL_A)},
        headers=auth(other),
    )
    assert response.status_code == 403
    assert count_credentials(user_id_for(EMAIL_A)) == 1


def test_req_05_ac6_pending_account_revoke_403(client):
    admin_token(client)
    account, pending_token = pending_session(client, "ds-revocar-pendiente@example.com")
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(pending_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_05_ac7_cancelled_account_revoke_403(client):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "ds-revocar-cancelada@example.com"
    )
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(cancelled_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_05_ac8_deleted_account_revoke_403(client):
    token = admin_token(client)
    account, deleted_token = deleted_session(
        client, token, "ds-revocar-eliminada@example.com"
    )
    response = client.delete(f"{DEEPSEEK_API}/clave", headers=auth(deleted_token))
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_05_ac9_ai_ignores_revoked_key(client):
    student = _configured_student(client)
    client.delete(f"{DEEPSEEK_API}/clave", headers=auth(student))
    validate = client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    assert validate.status_code == 404
    estado = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student)).json()
    assert estado["status"] == "no_configurada"


def test_req_05_unauthorized_401_no_mutation(client):
    student = _configured_student(client)
    owner_id = user_id_for(EMAIL_A)
    client.cookies.clear()
    response = client.delete(f"{DEEPSEEK_API}/clave")
    assert response.status_code == 401
    assert count_credentials(owner_id) == 1
    assert student


def test_req_06_ac1_own_consumption_200(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services,
        "fetch_consumption",
        lambda key: {"tokens_used": 4321, "cost_usd": 0.125, "period": "2026-05"},
    )
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(student))
    assert response.status_code == 200
    body = response.json()
    assert body["tokens_used"] == 4321
    assert body["cost_usd"] == 0.125
    assert body["period"] == "2026-05"
    assert body["key_fingerprint"] == "1234"
    records = consumption_records(user_id_for(EMAIL_A))
    assert len(records) == 1
    assert records[0].tokens_used == 4321


def test_req_06_ac2_no_key_404_guidance(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(student))
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert "No hay clave configurada" in detail
    assert "registr" in detail.lower()


def test_req_06_ac3_unauthenticated_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.get(f"{DEEPSEEK_API}/consumo")
    assert response.status_code == 401


def test_req_06_ac4_foreign_consumption_403(client):
    token = admin_token(client)
    approved_student(client, token, EMAIL_A)
    other = approved_student(client, token, EMAIL_B)
    response = client.get(
        f"{DEEPSEEK_API}/consumo",
        params={"user_id": user_id_for(EMAIL_A)},
        headers=auth(other),
    )
    assert response.status_code == 403


def test_req_06_ac5_provider_failure_502(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(deepseek_services, "fetch_consumption", _raise_provider)
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(student))
    assert response.status_code == 502


def test_req_06_ac6_no_full_key_exposed(client, monkeypatch):
    student = _configured_student(client)
    monkeypatch.setattr(
        deepseek_services,
        "fetch_consumption",
        lambda key: {"tokens_used": 10, "cost_usd": 0.01, "period": "2026-05"},
    )
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(student))
    assert SAMPLE_KEY not in response.text
    assert response.json()["key_fingerprint"] == "1234"


def test_req_06_pending_account_403(client, monkeypatch):
    admin_token(client)
    account, pending_token = pending_session(client, "ds-consumo-pendiente@example.com")
    monkeypatch.setattr(
        deepseek_services,
        "fetch_consumption",
        lambda key: {"tokens_used": 1, "cost_usd": 0.0, "period": "2026-05"},
    )
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(pending_token))
    assert response.status_code == 403
    assert consumption_records(account["id"]) == []


def test_req_06_cancelled_account_403(client, monkeypatch):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "ds-consumo-cancelada@example.com"
    )
    monkeypatch.setattr(
        deepseek_services,
        "fetch_consumption",
        lambda key: {"tokens_used": 1, "cost_usd": 0.0, "period": "2026-05"},
    )
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(cancelled_token))
    assert response.status_code == 403
    assert consumption_records(account["id"]) == []


def test_req_06_deleted_account_403(client, monkeypatch):
    token = admin_token(client)
    account, deleted_token = deleted_session(
        client, token, "ds-consumo-eliminada@example.com"
    )
    monkeypatch.setattr(
        deepseek_services,
        "fetch_consumption",
        lambda key: {"tokens_used": 1, "cost_usd": 0.0, "period": "2026-05"},
    )
    response = client.get(f"{DEEPSEEK_API}/consumo", headers=auth(deleted_token))
    assert response.status_code == 403
    assert consumption_records(account["id"]) == []
