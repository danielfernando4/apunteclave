"""Utilidades de siembra para los tests del módulo de clave de DeepSeek."""

from __future__ import annotations

import sqlalchemy as sa

from backend.conexi_n_de_la_clave_de_deepseek.models import (
    DeepSeekConsumption,
    DeepSeekCredential,
    DeepSeekValidationLog,
)
from backend.database import SessionLocal
from tests.helpers import auth, get_user

DEEPSEEK_API = "/api/conexi_n_de_la_clave_de_deepseek"
SAMPLE_KEY = "sk-test-secret-abcd1234"
REPLACED_KEY = "sk-test-replaced-wxyz9876"


def register_key(client, token: str, key: str = SAMPLE_KEY) -> dict:
    response = client.post(
        f"{DEEPSEEK_API}/clave", json={"api_key": key}, headers=auth(token)
    )
    assert response.status_code == 201, response.text
    return response.json()


def user_id_for(email: str) -> int:
    user = get_user(email)
    assert user is not None, f"Usuario no encontrado: {email}"
    return user.id


def credential_of(user_id: int) -> DeepSeekCredential | None:
    with SessionLocal() as db:
        return db.execute(
            sa.select(DeepSeekCredential).where(DeepSeekCredential.user_id == user_id)
        ).scalar_one_or_none()


def count_credentials(user_id: int) -> int:
    with SessionLocal() as db:
        return int(
            db.execute(
                sa.select(sa.func.count(DeepSeekCredential.id)).where(
                    DeepSeekCredential.user_id == user_id
                )
            ).scalar_one()
        )


def validation_logs(credential_id: int) -> list[DeepSeekValidationLog]:
    with SessionLocal() as db:
        return list(
            db.execute(
                sa.select(DeepSeekValidationLog).where(
                    DeepSeekValidationLog.credential_id == credential_id
                )
            )
            .scalars()
            .all()
        )


def consumption_records(user_id: int) -> list[DeepSeekConsumption]:
    with SessionLocal() as db:
        return list(
            db.execute(
                sa.select(DeepSeekConsumption).where(
                    DeepSeekConsumption.owner_user_id == user_id
                )
            )
            .scalars()
            .all()
        )
