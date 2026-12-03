from uuid import uuid4

import pytest
from sqlalchemy import select

from nexus_ai.audit.contracts import AuditIntent
from nexus_ai.domain.events.models import EventOutboxRecord
from nexus_ai.domain.humans.models import HumanHandoffRecord
from nexus_ai.humans.entities import AssignmentActionRequest, OwnershipMode, ReturnToAiRequest
from tests.integration.test_agent_service import _provision
from tests.integration.test_human_operations_service import _claimed

pytestmark = [pytest.mark.anyio, pytest.mark.integration]


@pytest.mark.parametrize("fail_acceptance_audit", [False, True])
async def test_human_to_ai_acceptance_audit_is_atomic_and_replay_safe(
    human_stack, make_organization, make_tool_principal, monkeypatch, fail_acceptance_audit
):
    organization = await make_organization()
    principal = await make_tool_principal(organization)
    agent = await _provision(human_stack.agents, organization.id)
    claim, conversation = await _claimed(human_stack, organization, principal)
    await human_stack.service.accept_assignment(
        organization.id,
        claim.assignment.id,
        AssignmentActionRequest(
            claim_token=claim.claim_token,
            lease_version=claim.assignment.lease_version,
            ownership_generation=claim.ownership_generation,
        ),
        actor_user_id=principal.user_id,
    )
    ownership = await human_stack.service.get_ownership(organization.id, conversation.id)
    request = ReturnToAiRequest(
        claim_token=claim.claim_token,
        lease_version=claim.assignment.lease_version,
        ownership_generation=ownership.ownership_generation,
        agent_id=agent.id,
        context="Private handoff context must not enter audit.",
        idempotency_key=f"audit:return:{uuid4().hex}",
    )

    from nexus_ai.humans import service as human_service

    original_emit = human_service.emit_audit

    async def fail_acceptance(*args, **kwargs):
        metadata = kwargs.get("metadata")
        if (
            kwargs["action"] == "human.handoff.human_to_ai"
            and metadata is not None
            and metadata.state == "ACCEPTED"
        ):
            raise RuntimeError("injected acceptance audit failure")
        return await original_emit(*args, **kwargs)

    if fail_acceptance_audit:
        monkeypatch.setattr(human_service, "emit_audit", fail_acceptance)
        with pytest.raises(RuntimeError, match="injected acceptance audit failure"):
            await human_stack.service.return_to_ai(
                organization.id, claim.assignment.id, request, principal=principal
            )
        async with human_stack.database.tenant_transaction(organization.id) as tenant:
            handoff = await tenant.session.scalar(
                select(HumanHandoffRecord).where(
                    HumanHandoffRecord.idempotency_key == request.idempotency_key
                )
            )
            assert handoff.state == "AI_RETURN_PENDING"
            assert handoff.p13_session_id is None
        ownership = await human_stack.service.get_ownership(organization.id, conversation.id)
        assert ownership.mode is OwnershipMode.UNASSIGNED
        monkeypatch.setattr(human_service, "emit_audit", original_emit)

    accepted = await human_stack.service.return_to_ai(
        organization.id, claim.assignment.id, request, principal=principal
    )
    replay = await human_stack.service.return_to_ai(
        organization.id, claim.assignment.id, request, principal=principal
    )
    assert accepted.mode is OwnershipMode.AI
    assert replay.ai_session_id == accepted.ai_session_id
    async with human_stack.database.tenant_transaction(organization.id) as tenant:
        handoff = await tenant.session.scalar(
            select(HumanHandoffRecord).where(
                HumanHandoffRecord.idempotency_key == request.idempotency_key
            )
        )
        rows = await tenant.session.scalars(
            select(EventOutboxRecord).where(EventOutboxRecord.event_type == AuditIntent.EVENT_TYPE)
        )
        intents = [AuditIntent.model_validate(row.envelope["payload"]) for row in rows]
        facts = [
            intent
            for intent in intents
            if intent.action == "human.handoff.human_to_ai" and intent.metadata.state == "ACCEPTED"
        ]
        assert len(facts) == 1
        assert facts[0].target_id == handoff.id
        assert facts[0].metadata.related_id == accepted.ai_session_id
        assert facts[0].actor.kind == "HUMAN"
        assert facts[0].actor.user_id == principal.user_id
        assert facts[0].actor.session_id == principal.session_id
        assert "Private handoff" not in facts[0].model_dump_json()
