from __future__ import annotations

from sqlalchemy import func, select

from backend.acceso_perfil_de_estudio_y_administraci_n_de_cuentas.models import User
from backend.database import SessionLocal
from tests.helpers import (
    ADMIN_PAYLOAD,
    API,
    STUDENT_PASSWORD,
    auth,
    create_approved_student,
    get_user,
    login,
    login_token,
    make_manual_session,
    register_student,
    setup_admin,
)


def test_req_01_ac1_setup_available_when_no_admin(client):
    response = client.get(f"{API}/setup-status")
    assert response.status_code == 200
    assert response.json() == {"completed": False}


def test_req_01_ac2_setup_creates_approved_admin(client):
    data = setup_admin(client)
    assert data["user"]["role"] == "admin"
    assert data["user"]["status"] == "approved"
    me = client.get(f"{API}/me", headers=auth(data["access_token"]))
    assert me.status_code == 200
    assert me.json()["email"] == ADMIN_PAYLOAD["email"]


def test_req_01_ac3_setup_blocked_when_admin_exists(client):
    setup_admin(client)
    second = client.post(
        f"{API}/setup",
        json={
            "full_name": "Otro Administrador",
            "email": "otro@example.com",
            "password": "OtraClave2024",
        },
    )
    assert second.status_code == 409
    assert second.json()["detail"] == "La configuración inicial ya fue completada"
    assert client.get(f"{API}/setup-status").json() == {"completed": True}


def test_req_01_ac4_setup_missing_fields_422(client):
    response = client.post(
        f"{API}/setup", json={"full_name": "", "email": "", "password": ""}
    )
    assert response.status_code == 422
    fields = {error["field"] for error in response.json()["detail"]}
    assert {"full_name", "email", "password"} <= fields
    assert client.get(f"{API}/setup-status").json() == {"completed": False}


def test_req_01_ac5_register_and_login_blocked_without_admin(client):
    register = client.post(
        f"{API}/auth/register",
        json={
            "full_name": "Sin Admin",
            "email": "sinadmin@example.com",
            "password": STUDENT_PASSWORD,
            "education_level": "Secundaria",
            "subjects": ["Matemáticas"],
        },
    )
    assert register.status_code == 409
    assert register.json()["detail"] == "La configuración inicial no está completada"
    login_response = login(client, "sinadmin@example.com", STUDENT_PASSWORD)
    assert login_response.status_code == 409
    assert get_user("sinadmin@example.com") is None


def test_req_01_ac6_single_admin_invariant(client):
    setup_admin(client)
    for attempt in range(2):
        response = client.post(
            f"{API}/setup",
            json={
                "full_name": f"Admin {attempt}",
                "email": f"admin{attempt}@example.com",
                "password": "ClaveSegura2024",
            },
        )
        assert response.status_code == 409
    with SessionLocal() as db:
        admins = db.execute(
            select(func.count()).select_from(User).where(User.role == "admin")
        ).scalar_one()
    assert admins == 1


def test_req_01_weak_password_422(client):
    response = client.post(
        f"{API}/setup",
        json={
            "full_name": "Admin Débil",
            "email": "debil@example.com",
            "password": "corta",
        },
    )
    assert response.status_code == 422
    assert client.get(f"{API}/setup-status").json() == {"completed": False}


def test_req_02_ac1_register_creates_pending(client):
    setup_admin(client)
    account = register_student(client, email="nuevo@example.com")
    assert account["role"] == "student"
    assert account["status"] == "pending"
    assert account["email"] == "nuevo@example.com"


def test_req_02_ac2_duplicate_email_409(client):
    setup_admin(client)
    register_student(client, email="duplicado@example.com")
    response = client.post(
        f"{API}/auth/register",
        json={
            "full_name": "Duplicado",
            "email": "duplicado@example.com",
            "password": STUDENT_PASSWORD,
            "education_level": "Secundaria",
            "subjects": ["Historia"],
        },
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "El identificador ya está en uso"


def test_req_02_ac3_missing_fields_422(client):
    setup_admin(client)
    response = client.post(
        f"{API}/auth/register",
        json={
            "full_name": "Incompleto",
            "email": "incompleto@example.com",
            "password": STUDENT_PASSWORD,
        },
    )
    assert response.status_code == 422
    fields = {error["field"] for error in response.json()["detail"]}
    assert {"education_level", "subjects"} <= fields


def test_req_02_ac4_pending_cannot_access_space(client):
    setup_admin(client)
    account = register_student(client, email="pendiente@example.com")
    token = make_manual_session(account["id"], "pending-session-token")
    response = client.get(f"{API}/espacio", headers=auth(token))
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta está pendiente de aprobación"
    login_response = login(client, "pendiente@example.com", STUDENT_PASSWORD)
    assert login_response.status_code == 403


def test_req_02_ac5_unique_identifier_and_status(client):
    admin = setup_admin(client)
    register_student(client, email="Unico@Example.com")
    stored = get_user("unico@example.com")
    assert stored is not None
    assert stored.email == "unico@example.com"
    accounts = client.get(
        f"{API}/admin/cuentas", headers=auth(admin["access_token"])
    ).json()
    matching = [account for account in accounts if account["email"] == "unico@example.com"]
    assert len(matching) == 1
    assert matching[0]["status"] == "pending"


def test_req_02_weak_password_422(client):
    setup_admin(client)
    response = client.post(
        f"{API}/auth/register",
        json={
            "full_name": "Clave Débil",
            "email": "clavedebil@example.com",
            "password": "123",
            "education_level": "Secundaria",
            "subjects": ["Matemáticas"],
        },
    )
    assert response.status_code == 422
    assert get_user("clavedebil@example.com") is None


def test_req_03_ac1_approved_login_success(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="aprobado@example.com")
    response = login(client, "aprobado@example.com", STUDENT_PASSWORD)
    assert response.status_code == 200
    assert response.json()["user"]["status"] == "approved"
    token = response.json()["access_token"]
    me = client.get(f"{API}/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["email"] == "aprobado@example.com"


def test_req_03_ac2_invalid_credentials_401(client):
    setup_admin(client)
    wrong_password = login(client, ADMIN_PAYLOAD["email"], "ClaveEquivocada")
    assert wrong_password.status_code == 401
    assert wrong_password.json()["detail"] == "Credenciales no válidas"
    unknown = login(client, "desconocido@example.com", "ClaveCualquiera")
    assert unknown.status_code == 401
    assert unknown.json()["detail"] == "Credenciales no válidas"


def test_req_03_ac3_pending_login_403(client):
    setup_admin(client)
    register_student(client, email="aunpendiente@example.com")
    response = login(client, "aunpendiente@example.com", STUDENT_PASSWORD)
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta está pendiente de aprobación"


def test_req_03_ac4_cancelled_login_403(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="cancelado@example.com"
    )
    client.post(
        f"{API}/admin/cuentas/{account['id']}/cancelar",
        headers=auth(admin["access_token"]),
    )
    response = login(client, "cancelado@example.com", STUDENT_PASSWORD)
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_03_ac4_deleted_login_403(client):
    admin = setup_admin(client)
    account = create_approved_student(
        client, admin["access_token"], email="eliminado@example.com"
    )
    client.delete(
        f"{API}/admin/cuentas/{account['id']}", headers=auth(admin["access_token"])
    )
    response = login(client, "eliminado@example.com", STUDENT_PASSWORD)
    assert response.status_code == 403
    assert response.json()["detail"] == "La cuenta no está habilitada"


def test_req_03_ac5_admin_login_success(client):
    setup_admin(client)
    response = login(client, ADMIN_PAYLOAD["email"], ADMIN_PAYLOAD["password"])
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    token = response.json()["access_token"]
    accounts = client.get(f"{API}/admin/cuentas", headers=auth(token))
    assert accounts.status_code == 200


def test_req_03_ac6_credentials_validated_before_access(client):
    setup_admin(client)
    client.cookies.clear()
    failed = login(client, ADMIN_PAYLOAD["email"], "ClaveIncorrecta")
    assert failed.status_code == 401
    assert "access_token" not in failed.json()
    me = client.get(f"{API}/me")
    assert me.status_code == 401


def test_req_03_header_escalation_403(client):
    admin = setup_admin(client)
    create_approved_student(client, admin["access_token"], email="escalada@example.com")
    token = login_token(client, "escalada@example.com")
    response = client.get(
        f"{API}/admin/cuentas",
        headers={
            **auth(token),
            "X-Actor-Role": "admin",
            "X-Actor-Id": "1",
            "X-Actor-Rol": "admin",
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No autorizado"
