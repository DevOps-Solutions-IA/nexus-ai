"""Deterministic persisted race boundaries; no live provider calls."""

import asyncio

import pytest
from sqlalchemy import text

from nexus_ai.compliance.contracts import Action, ComplianceConflict, HoldInput
from nexus_ai.compliance.service import ComplianceService
from nexus_ai.domain.otp.repository import OtpChallengeRepository
from nexus_ai.otp.entities import IssueOtpRequest, OtpChannel
from nexus_ai.otp.errors import OtpIdempotencyConflictError
from nexus_ai.sentinel.contracts import IncidentState
from nexus_ai.sentinel.errors import SentinelConflict
from nexus_ai.telephony.entities import CreateCallRequest
from nexus_ai.telephony.errors import TelephonyIdempotencyConflictError
from tests.concurrency.test_otp_concurrency import _account as otp_account
from tests.concurrency.test_telephony_concurrency import _account as tel_account
from tests.concurrency.test_telephony_concurrency import _number
from tests.integration import test_sentinel_persistence as sentinel_tests
from tests.integration.test_campaign_scheduled_release_bridge import (
    _bind,
    _dispatch_scheduled_release,
)
from tests.integration.test_sentinel_persistence import signal, store

sentinel_database = sentinel_tests.database

pytestmark = [pytest.mark.anyio, pytest.mark.integration]


async def ordered(monkeypatch, service, method, winner, loser, *, late=False):
    """Force loser past preflight, then await winner's real committed result."""
    reached, release = asyncio.Event(), asyncio.Event()
    original = getattr(service, method)
    task = None
    internal = False

    async def pause(*args, **kwargs):
        nonlocal internal
        if asyncio.current_task() is task:
            internal = True
            if not late:
                reached.set()
                await asyncio.wait_for(release.wait(), 10)
        return await original(*args, **kwargs)

    monkeypatch.setattr(service, method, pause)
    if late:
        lookup = OtpChallengeRepository.by_idempotency_key

        async def lookup_pause(repo, key):
            result = await lookup(repo, key)
            if asyncio.current_task() is task and internal and not reached.is_set():
                assert result is None
                reached.set()
                await asyncio.wait_for(release.wait(), 10)
            return result

        monkeypatch.setattr(OtpChallengeRepository, "by_idempotency_key", lookup_pause)
    task = asyncio.create_task(loser())
    try:
        await asyncio.wait_for(reached.wait(), 10)
        first = await winner()
        release.set()
        second = (await asyncio.wait_for(asyncio.gather(task, return_exceptions=True), 10))[0]
        return first, second
    finally:
        release.set()
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)


@pytest.mark.parametrize("mode", ["replay", "conflict", "late_winner", "late_conflict"])
async def test_otp_persist_ordered(otp_stack, make_organization, monkeypatch, mode):
    org = await make_organization()
    account = await otp_account(otp_stack, org.id)
    req = IssueOtpRequest(
        purpose="GENERIC_VERIFICATION",
        channel=OtpChannel.SMS,
        destination="+14155550100",
        messaging_account_id=account.id,
        idempotency_key="p22-real-otp-boundary",
    )
    other = req.model_copy(update={"destination": "+14155550101"}) if mode == "conflict" else req

    if mode == "late_conflict":
        other_account = await otp_account(otp_stack, org.id)
        other = req.model_copy(update={"messaging_account_id": other_account.id})

    async def issue(payload):
        return await otp_stack.service.issue(org.id, payload)

    before = len(otp_stack.transport.requests)
    first, second = await ordered(
        monkeypatch,
        otp_stack.service,
        "_persist_issued",
        lambda: issue(req),
        lambda: issue(other),
        late=mode in {"late_winner", "late_conflict"},
    )
    if mode in {"conflict", "late_conflict"}:
        assert isinstance(second, OtpIdempotencyConflictError)
    else:
        assert second.challenge_id == first.challenge_id
        assert second.replayed
    assert len(otp_stack.transport.requests) == before + 1
    async with otp_stack.database.tenant_transaction(org.id) as tenant:
        assert (
            await tenant.session.scalar(
                text("SELECT count(*) FROM otp_challenges WHERE idempotency_key=:k"),
                {"k": req.idempotency_key},
            )
            == 1
        )


@pytest.mark.parametrize("conflict", [False, True])
async def test_tel_persist_ordered(telephony_stack, make_organization, monkeypatch, conflict):
    org = await make_organization()
    account = await tel_account(telephony_stack, org.id)
    number = await _number(telephony_stack, org.id, account)
    req = CreateCallRequest(
        provider_account_id=account.id,
        from_number_id=number.id,
        destination="+14155550199",
        idempotency_key="p22-real-tel-boundary",
    )
    other = req.model_copy(update={"destination": "+14155550198"}) if conflict else req

    async def call(payload):
        return await telephony_stack.service.create_call(org.id, None, payload)

    first, second = await ordered(
        monkeypatch,
        telephony_stack.service,
        "_persist_created",
        lambda: call(req),
        lambda: call(other),
    )
    if conflict:
        assert isinstance(second, TelephonyIdempotencyConflictError)
    else:
        assert second.id == first.id
    sends = [
        r
        for r in telephony_stack.transport.requests
        if r["method"] == "POST" and "calls" in r["url"]
    ]
    assert len(sends) == 1
    async with telephony_stack.database.tenant_transaction(org.id) as tenant:
        assert (
            await tenant.session.scalar(
                text("SELECT count(*) FROM telephony_calls WHERE idempotency_key=:k"),
                {"k": req.idempotency_key},
            )
            == 1
        )


async def test_campaign_persisted_exact_replay(campaign_stack, make_organization):
    org = await make_organization()
    _, run, occurrence = await _dispatch_scheduled_release(campaign_stack, org.id)
    first = await _bind(campaign_stack, org.id, run, occurrence)
    second = await _bind(campaign_stack, org.id, run, occurrence)
    assert first.id == second.id == run.id
    assert (
        first.release_schedule_occurrence_id
        == second.release_schedule_occurrence_id
        == occurrence.id
    )
    assert (
        first.release_workflow_run_id
        == second.release_workflow_run_id
        == occurrence.workflow_run_id
    )


async def test_compliance_real_active_hold(compliance_env):
    env = compliance_env
    await env.service.create_hold(
        env.principal, HoldInput(subject_id=env.customer.id, reason_code="LEGAL")
    )
    async with env.database.tenant_transaction(env.organization.id) as tenant:
        with pytest.raises(ComplianceConflict, match="active legal hold"):
            await ComplianceService._holds(tenant, env.customer.id, Action.DELETE)


async def test_sentinel_real_stale_revision(sentinel_database):
    item = signal()
    service = store(sentinel_database, [item])
    _, identity = await service.ingest(item)
    assert await service.transition(identity, 1, IncidentState.TRIAGED) == 2
    with pytest.raises(SentinelConflict, match="incident_revision_conflict"):
        await service.transition(identity, 1, IncidentState.CLOSED)
