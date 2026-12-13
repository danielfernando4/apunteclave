"""Entorno Alembic generado por KOSMO."""
from __future__ import annotations

import importlib
import os
import pkgutil
from logging.config import fileConfig

import backend as backend_pkg
from alembic import context
from sqlalchemy import engine_from_config, pool

from backend.database import Base

for _finder, module_name, _ispkg in pkgutil.walk_packages(
    backend_pkg.__path__, backend_pkg.__name__ + "."
):
    if module_name.endswith(".models") or ".models." in module_name:
        importlib.import_module(module_name)

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)

def _normalize_sync_url(raw_url: str) -> str:
    if raw_url.startswith("postgres://"):
        return "postgresql+psycopg://" + raw_url[len("postgres://") :]
    if raw_url.startswith("postgresql://"):
        return "postgresql+psycopg://" + raw_url[len("postgresql://") :]
    return raw_url


database_url = _normalize_sync_url(os.getenv("DATABASE_URL", "sqlite:///./app.db"))
config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
        render_as_batch=database_url.startswith("sqlite"),
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
            render_as_batch=database_url.startswith("sqlite"),
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
