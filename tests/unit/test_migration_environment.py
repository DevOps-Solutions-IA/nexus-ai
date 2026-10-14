"""Alembic online migration engines close after successful and failed runs."""

import runpy
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from alembic import context
from sqlalchemy.ext import asyncio as sqlalchemy_asyncio


@pytest.mark.parametrize("fails", [False, True])
def test_online_migration_disposes_engine_even_when_migration_fails(monkeypatch, fails):
    connection = SimpleNamespace(
        run_sync=AsyncMock(side_effect=RuntimeError("migration failed") if fails else None)
    )

    @asynccontextmanager
    async def connect():
        yield connection

    engine = SimpleNamespace(connect=connect, dispose=AsyncMock())
    configuration = SimpleNamespace(
        config_file_name=None,
        config_ini_section="alembic",
        get_section=lambda section, default: {},
    )
    monkeypatch.setattr(context, "config", configuration, raising=False)
    monkeypatch.setattr(context, "is_offline_mode", lambda: False)
    monkeypatch.setattr(
        context, "get_x_argument", lambda **kwargs: {"dsn": "postgresql+asyncpg://unused"}
    )
    monkeypatch.setattr(
        sqlalchemy_asyncio, "async_engine_from_config", lambda *args, **kwargs: engine
    )
    path = Path(__file__).parents[2] / "migrations/env.py"
    if fails:
        with pytest.raises(RuntimeError, match="migration failed"):
            runpy.run_path(str(path))
    else:
        runpy.run_path(str(path))
    connection.run_sync.assert_awaited_once()
    engine.dispose.assert_awaited_once()
