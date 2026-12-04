"""The negative RLS startup test must use the selected QA database."""

from __future__ import annotations

import asyncio
from typing import Any
from unittest.mock import patch

from sqlalchemy.engine import make_url

from nexus_ai.core.errors import ConfigurationError
from tests.integration import test_runtime_role_security as target


def test_negative_security_check_uses_configured_database(monkeypatch: Any) -> None:
    selected_dsn = "postgresql://qa:synthetic@127.0.0.1:25432/isolated"
    monkeypatch.setattr(target, "SUPERUSER_DSN", selected_dsn)
    captured: dict[str, str] = {}

    class Lifespan:
        def __init__(self, settings: Any) -> None:
            pass

        async def startup(self) -> None:
            raise ConfigurationError("bypass tenant RLS")

        async def shutdown(self) -> None:
            pass

    def env(**settings: str) -> Any:
        captured.update(settings)
        return object()

    with patch("nexus_ai.core.lifecycle.ApplicationLifespan", Lifespan):
        asyncio.run(target.test_startup_fails_closed_when_role_can_bypass_rls("unused", env))
    assert make_url(captured["NXS_DATABASE__DSN"]) == make_url(selected_dsn).set(
        drivername="postgresql+asyncpg"
    )
