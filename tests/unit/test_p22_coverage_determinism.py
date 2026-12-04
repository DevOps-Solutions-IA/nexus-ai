"""Focused deterministic boundary contracts; fake persistence, real service decisions."""

from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from nexus_ai.compliance.contracts import DESTRUCTIVE, ComplianceConflict
from nexus_ai.compliance.service import ComplianceService
from nexus_ai.domain.campaigns import repository as campaign
from nexus_ai.otp import service as otp
from nexus_ai.sentinel.contracts import IncidentState
from nexus_ai.sentinel.errors import SentinelConflict
from nexus_ai.sentinel.service import SentinelStore
from nexus_ai.telephony import service as tel
from nexus_ai.voice.service import VoiceService

pytestmark = pytest.mark.anyio


def _db(tenant):
    @asynccontextmanager
    async def transaction(*_args):
        yield tenant

    return SimpleNamespace(tenant_transaction=transaction, transaction=transaction)


async def test_active_hold_denies_destructive_action():
    session = SimpleNamespace(scalar=AsyncMock(return_value=uuid4()))
    with pytest.raises(ComplianceConflict, match="active legal hold"):
        await ComplianceService._holds(
            SimpleNamespace(session=session), uuid4(), next(iter(DESTRUCTIVE))
        )
    session.scalar.assert_awaited_once()


async def test_scheduled_release_exact_replay_no_transition(monkeypatch):
    ids = [uuid4() for _ in range(5)]
    row = SimpleNamespace(
        campaign_id=ids[0],
        release_schedule_occurrence_id=ids[1],
        release_workflow_run_id=ids[2],
    )
    result = object()
    serializer = AsyncMock()

    # Serialization is not the contract under test; preserve its synchronous shape.
    def serialize(value):
        assert value is row
        return result

    monkeypatch.setattr(campaign, "_run", serialize)
    repo = SimpleNamespace(
        run_row=AsyncMock(return_value=row),
        campaign_row=AsyncMock(return_value=object()),
        transition=serializer,
    )
    assert (
        await campaign.CampaignRepository.bind_scheduled_release(
            repo,
            ids[3],
            schedule_id=ids[4],
            occurrence_id=ids[1],
            workflow_run_id=ids[2],
            workflow_version_id=uuid4(),
        )
        is result
    )
    assert repo.run_row.await_count == 2
    serializer.assert_not_awaited()


@pytest.mark.parametrize("mode", ["replay", "conflict", "late_winner"])
async def test_otp_locked_claim_boundary(monkeypatch, mode):
    prior = SimpleNamespace(
        idempotency_key="same-key", request_fingerprint="other" if mode == "conflict" else "fp"
    )
    repo = SimpleNamespace(
        by_idempotency_key=AsyncMock(return_value=None if mode == "late_winner" else prior),
        count_issued_since=AsyncMock(return_value=0),
        active_for_subject=AsyncMock(return_value=prior),
        insert=AsyncMock(),
        apply=AsyncMock(),
    )
    monkeypatch.setattr(otp, "OtpChallengeRepository", lambda _tenant: repo)
    service = SimpleNamespace(
        _db=_db(object()),
        _settings=SimpleNamespace(
            otp=SimpleNamespace(issue_window_seconds=60, max_issues_per_window=5)
        ),
        _enqueue_event=AsyncMock(),
    )
    create = SimpleNamespace(idempotency_key="same-key", request_fingerprint="fp")

    async def claim():
        return await otp.OtpService._persist_issued(
            service, uuid4(), create, "dest", "purpose", datetime.now(UTC)
        )

    if mode == "conflict":
        with pytest.raises(otp.OtpIdempotencyConflictError):
            await claim()
    else:
        result = await claim()
        assert result.challenge is prior and not result.is_owner
    repo.insert.assert_not_awaited()
    repo.apply.assert_not_awaited()
    service._enqueue_event.assert_not_awaited()
    if mode == "late_winner":
        repo.active_for_subject.assert_awaited_once_with("dest", "purpose", for_update=True)
    else:
        repo.active_for_subject.assert_not_awaited()


async def test_sentinel_stale_revision_denies_transition():
    incident = SimpleNamespace(revision=2, state="OPEN")
    service = SimpleNamespace(database=_db(object()), _incident=AsyncMock(return_value=incident))
    with pytest.raises(SentinelConflict, match="incident_revision_conflict"):
        await SentinelStore.transition(service, uuid4(), 1, next(iter(IncidentState)))
    assert incident.revision == 2 and incident.state == "OPEN"


@pytest.mark.parametrize("conflict", [False, True])
async def test_telephony_locked_claim_boundary(monkeypatch, conflict):
    prior = SimpleNamespace(request_fingerprint="other" if conflict else "fp")
    repo = SimpleNamespace(by_idempotency_key=AsyncMock(return_value=prior), insert=AsyncMock())
    monkeypatch.setattr(tel, "TelephonyCallRepository", lambda _tenant: repo)
    service = SimpleNamespace(
        _db=_db(object()), _sip_permits=None, _enqueue_state_event=AsyncMock()
    )

    async def claim():
        return await tel.TelephonyService._persist_created(
            service,
            uuid4(),
            uuid4(),
            SimpleNamespace(provider="fake"),
            SimpleNamespace(e164="+14155550100", display_name=None),
            SimpleNamespace(kind=tel.DestinationKind.PHONE),
            "+14155550199",
            SimpleNamespace(idempotency_key="same-key"),
            "fp",
        )

    if conflict:
        with pytest.raises(tel.TelephonyIdempotencyConflictError):
            await claim()
    else:
        result = await claim()
        assert result.call is prior and not result.is_owner
    repo.insert.assert_not_awaited()
    service._enqueue_state_event.assert_not_awaited()


async def test_voice_join_absent_task_is_safe():
    service = SimpleNamespace(_tasks={})
    assert await VoiceService.join(service, uuid4()) is None
    assert not service._tasks
