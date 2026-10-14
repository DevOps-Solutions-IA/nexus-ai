from uuid import UUID, uuid7

import pytest

from nexus_ai.audit.platform.contracts import PlatformAuditActor
from nexus_ai.audit.platform.producer import emit_platform_audit
from nexus_ai.audit.platform.worker import PlatformAuditWorker
from nexus_ai.domain.platform_audit.models import PlatformAuditRecord
from tests.integration.test_platform_audit import control
from tests.integration.test_platform_audit import database as database
from tests.integration.test_platform_audit import platform as platform

pytestmark = [pytest.mark.anyio, pytest.mark.integration]


async def test_platform_context_survives_source_journal_ledger_and_replay(platform, database):
    identifiers = {name: uuid7() for name in ("correlation_id", "causation_id", "request_id")}
    async with database.transaction() as session:
        identity = await emit_platform_audit(
            session,
            action="sentinel.proposal.recorded",
            target_type="proposal",
            target_id=UUID(int=1),
            actor=PlatformAuditActor(kind="SERVICE", service="sentinel-store"),
            **identifiers,
        )
    worker = PlatformAuditWorker(platform)
    record_id = await worker.process(identity)
    assert await worker.process(identity) == record_id
    async with platform.transaction() as session:
        record = await session.get(PlatformAuditRecord, record_id)
        assert record is not None
        assert record.fact["intent"]["organization_id"] is None
        assert {name: record.fact["intent"][name] for name in identifiers} == {
            name: str(value) for name, value in identifiers.items()
        }
    verified = await control(platform).verify("token")
    assert verified["complete"] and verified["through"] == 1
