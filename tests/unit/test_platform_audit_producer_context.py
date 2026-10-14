import datetime as dt
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from nexus_ai.audit.platform.contracts import PlatformAuditActor
from nexus_ai.audit.platform.producer import emit_platform_audit

pytestmark = pytest.mark.anyio


def _session():
    session = AsyncMock(spec=AsyncSession)
    result = Mock()
    result.one.return_value = ("nexus_sentinel", "nexus_sentinel", "")
    session.execute.return_value = result
    session.scalar.return_value = dt.datetime.now(dt.UTC)
    return session


def _source():
    return {
        "action": "sentinel.proposal.recorded",
        "target_type": "proposal",
        "target_id": uuid4(),
        "actor": PlatformAuditActor(kind="SERVICE", service="sentinel-store"),
    }


async def test_platform_source_preserves_explicit_context_identifiers():
    session = _session()
    identifiers = {"correlation_id": uuid4(), "causation_id": uuid4(), "request_id": uuid4()}
    await emit_platform_audit(session, **_source(), **identifiers)
    payload = session.execute.await_args_list[1].args[0].compile().params["payload"]
    assert {name: payload[name] for name in identifiers} == {
        name: str(value) for name, value in identifiers.items()
    }
    assert payload["organization_id"] is None
    assert payload["scope"] == "PLATFORM"


async def test_platform_source_unsupplied_context_remains_unknown():
    session = _session()
    await emit_platform_audit(session, **_source())
    payload = session.execute.await_args_list[1].args[0].compile().params["payload"]
    assert payload["correlation_id"] is None
    assert payload["causation_id"] is None
    assert payload["request_id"] is None


@pytest.mark.parametrize("field", ["correlation_id", "causation_id", "request_id"])
async def test_platform_source_rejects_malformed_identifier_before_insert(field):
    session = _session()
    with pytest.raises(ValidationError):
        await emit_platform_audit(session, **_source(), **{field: "not-a-uuid"})
    assert session.execute.await_count == 1
