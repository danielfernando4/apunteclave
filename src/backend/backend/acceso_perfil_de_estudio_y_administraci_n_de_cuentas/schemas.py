"""Esquemas Pydantic del módulo de acceso y administración de cuentas."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

Role = Literal["admin", "student"]
AccountStatus = Literal["pending", "approved", "cancelled", "deleted"]


def _strip(value):
    if isinstance(value, str):
        return value.strip()
    return value


def _normalize_email(value):
    if isinstance(value, str):
        return value.strip().lower()
    return value


NonEmptyName = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=255)
]
NonEmptyShort = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=120)
]
NormalizedEmail = Annotated[EmailStr, BeforeValidator(_normalize_email)]
Subject = Annotated[
    str, BeforeValidator(_strip), Field(min_length=1, max_length=120)
]


class _PasswordMixin(BaseModel):
    password: Annotated[str, Field(min_length=8, max_length=128)]

    @field_validator("password")
    @classmethod
    def _password_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("La contraseña no puede estar vacía")
        return value


class SetupRequest(_PasswordMixin):
    full_name: NonEmptyName
    email: NormalizedEmail
    password_confirm: str | None = None

    @model_validator(mode="after")
    def _passwords_match(self) -> SetupRequest:
        if self.password_confirm is not None and self.password_confirm != self.password:
            raise ValueError("Las contraseñas no coinciden")
        return self


class RegisterRequest(_PasswordMixin):
    full_name: NonEmptyName
    email: NormalizedEmail
    education_level: NonEmptyShort
    subjects: list[Subject] = Field(min_length=1)
    password_confirm: str | None = None

    @model_validator(mode="after")
    def _passwords_match(self) -> RegisterRequest:
        if self.password_confirm is not None and self.password_confirm != self.password:
            raise ValueError("Las contraseñas no coinciden")
        return self


class LoginRequest(BaseModel):
    email: NormalizedEmail
    password: Annotated[str, Field(min_length=1, max_length=128)]


class ProfileUpdate(BaseModel):
    full_name: NonEmptyName
    education_level: NonEmptyShort
    subjects: list[Subject] = Field(min_length=1)


class SetupStatus(BaseModel):
    completed: bool


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role
    status: AccountStatus
    full_name: str | None = None
    created_at: datetime
    updated_at: datetime
    last_login_at: datetime | None = None
    deleted_at: datetime | None = None


class SessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileOut(BaseModel):
    user_id: int
    full_name: str
    education_level: str
    subjects: list[str]
    updated_at: datetime


class StatusHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    previous_status: AccountStatus
    new_status: AccountStatus
    changed_at: datetime


class AccountOut(BaseModel):
    id: int
    email: str
    full_name: str | None = None
    role: Role
    status: AccountStatus
    education_level: str | None = None
    subjects: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
    status_history: list[StatusHistoryOut] = Field(default_factory=list)


class SpaceItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime


class SpaceOut(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    items: list[SpaceItemOut] = Field(default_factory=list)
