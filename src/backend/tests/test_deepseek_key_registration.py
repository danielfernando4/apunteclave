"""Tests de registro y estado de la clave de DeepSeek (REQ-01, REQ-03)."""

from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError

from backend.conexi_n_de_la_clave_de_deepseek import services as deepseek_services
from backend.conexi_n_de_la_clave_de_deepseek.models import DeepSeekCredential
from backend.database import SessionLocal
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
    count_credentials,
    credential_of,
    register_key,
    user_id_for,
)
from tests.helpers import auth, get_user

EMAIL_A = "deepseek-registro@example.com"
EMAIL_B = "deepseek-ajeno@example.com"


def test_req_01_ac1_register_key_positive(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": SAMPLE_KEY}, headers=auth(student)
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pendiente_validacion"
    assert body["key_fingerprint"] == "1234"
    assert "registrada" in body["message"].lower()

    estado = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert estado.status_code == 200
    assert estado.json()["status"] == "pendiente_validacion"
    assert estado.json()["configured"] is True


def test_req_01_ac3_key_not_returned_plain(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    body = register_key(client, student)
    assert SAMPLE_KEY not in str(body)

    estado = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert SAMPLE_KEY not in str(estado.json())
    assert estado.json()["key_fingerprint"] == "1234"

    credential = credential_of(user_id_for(EMAIL_A))
    assert credential is not None
    assert credential.encrypted_key != SAMPLE_KEY
    assert SAMPLE_KEY not in credential.encrypted_key


def test_req_01_ac4_empty_key_422(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": "   "}, headers=auth(student)
    )
    assert response.status_code == 422
    assert "La clave es obligatoria" in str(response.json())
    assert count_credentials(user_id_for(EMAIL_A)) == 0


def test_req_01_ac5_unauthenticated_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.post(f"{DEEPSEEK_API}/clave", json={"api_key": SAMPLE_KEY})
    assert response.status_code == 401


def test_req_01_ac6_pending_account_403(client):
    admin_token(client)
    account, pending_token = pending_session(client, "ds-pendiente@example.com")
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": SAMPLE_KEY}, headers=auth(pending_token)
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_01_ac7_cancelled_account_403(client):
    token = admin_token(client)
    account, cancelled_token = cancelled_session(
        client, token, "ds-cancelada@example.com"
    )
    response = client.post(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": SAMPLE_KEY},
        headers=auth(cancelled_token),
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_01_ac8_deleted_account_403(client):
    token = admin_token(client)
    account, deleted_token = deleted_session(client, token, "ds-eliminada@example.com")
    response = client.post(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": SAMPLE_KEY},
        headers=auth(deleted_token),
    )
    assert response.status_code == 403
    assert count_credentials(account["id"]) == 0


def test_req_01_ac9_foreign_user_403(client):
    token = admin_token(client)
    approved_student(client, token, EMAIL_A)
    other = approved_student(client, token, EMAIL_B)
    foreign_id = user_id_for(EMAIL_A)
    response = client.post(
        f"{DEEPSEEK_API}/clave",
        json={"api_key": SAMPLE_KEY, "user_id": foreign_id},
        headers=auth(other),
    )
    assert response.status_code == 403
    assert count_credentials(user_id_for(EMAIL_B)) == 0


def test_req_01_ac10_duplicate_register_409(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": SAMPLE_KEY}, headers=auth(student)
    )
    assert response.status_code == 409
    assert response.json()["detail"] == deepseek_services.MSG_KEY_EXISTS
    assert count_credentials(user_id_for(EMAIL_A)) == 1


def test_req_01_ac11_unique_user_key_invariant(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    owner_id = user_id_for(EMAIL_A)
    with SessionLocal() as db:
        db.add(
            DeepSeekCredential(
                user_id=owner_id,
                encrypted_key="cifrada",
                key_fingerprint="0000",
                status="pendiente_validacion",
            )
        )
        with pytest.raises(IntegrityError):
            db.commit()
    assert count_credentials(owner_id) == 1


def test_req_03_ac1_get_status_positive(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    response = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "pendiente_validacion"
    assert body["key_fingerprint"] == "1234"
    assert body["guidance"]
    assert body["configured"] is True


def test_req_03_ac2_invalid_shows_guidance(client, monkeypatch):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)
    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "invalida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    response = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "invalida"
    assert "reemplaz" in body["guidance"].lower()


def test_req_03_ac3_not_configured_shows_guidance(client):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    response = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "no_configurada"
    assert body["key_fingerprint"] is None
    assert body["configured"] is False
    assert "registr" in body["guidance"].lower()


def test_req_03_ac4_unauthenticated_401(client):
    admin_token(client)
    client.cookies.clear()
    response = client.get(f"{DEEPSEEK_API}/estado")
    assert response.status_code == 401


def test_req_03_ac5_foreign_user_403(client):
    token = admin_token(client)
    approved_student(client, token, EMAIL_A)
    other = approved_student(client, token, EMAIL_B)
    response = client.get(
        f"{DEEPSEEK_API}/estado",
        params={"user_id": user_id_for(EMAIL_A)},
        headers=auth(other),
    )
    assert response.status_code == 403


def test_req_03_ac6_latest_state_reflected(client, monkeypatch):
    token = admin_token(client)
    student = approved_student(client, token, EMAIL_A)
    register_key(client, student)

    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "invalida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    invalid = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student)).json()
    assert invalid["status"] == "invalida"

    monkeypatch.setattr(
        deepseek_services, "validate_key_with_provider", lambda key: "valida"
    )
    client.post(f"{DEEPSEEK_API}/validar", headers=auth(student))
    active = client.get(f"{DEEPSEEK_API}/estado", headers=auth(student)).json()
    assert active["status"] == "activa"
    assert active["last_validated_at"] is not None


def test_req_03_status_isolated_between_users(client):
    token = admin_token(client)
    first = approved_student(client, token, EMAIL_A)
    second = approved_student(client, token, EMAIL_B)
    register_key(client, first)
    second_status = client.get(f"{DEEPSEEK_API}/estado", headers=auth(second)).json()
    assert second_status["status"] == "no_configurada"
    assert get_user(EMAIL_B) is not None
