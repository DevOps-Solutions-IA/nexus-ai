import pytest
from sqlalchemy import select

from nexus_ai.audit.contracts import AuditIntent
from nexus_ai.campaigns.state_machine import CampaignRunState, CampaignState
from nexus_ai.domain.campaigns.repository import CampaignRepository
from nexus_ai.domain.events.models import EventOutboxRecord
from tests.integration.test_campaign_corrective_execution import _release_started
from tests.integration.test_campaign_service import prepared_campaign

pytestmark = [pytest.mark.anyio, pytest.mark.integration]


async def _start_facts(stack, organization_id):
    async with stack.database.tenant_transaction(organization_id) as tenant:
        rows = await tenant.session.scalars(
            select(EventOutboxRecord).where(EventOutboxRecord.event_type == AuditIntent.EVENT_TYPE)
        )
        return [
            AuditIntent.model_validate(row.envelope["payload"])
            for row in rows
            if row.envelope["payload"]["action"] == "campaign.started"
        ]


@pytest.mark.parametrize("failure_stage", ["audit", "materialization", "none"])
async def test_campaign_start_intent_commits_with_activation_once(
    campaign_stack, make_organization, monkeypatch, failure_stage
):
    from nexus_ai.campaigns import service as campaign_service

    organization = await make_organization()
    campaign, _ = await prepared_campaign(campaign_stack, organization.id)
    run = await _release_started(campaign_stack, organization.id, campaign)
    original_emit = campaign_service.emit_audit
    original_materialize = CampaignRepository.materialize_attempt_batch

    async def fail_audit(*args, **kwargs):
        if kwargs["action"] == "campaign.started":
            raise RuntimeError("injected start audit failure")
        return await original_emit(*args, **kwargs)

    async def fail_materialization(*args, **kwargs):
        raise RuntimeError("injected materialization failure")

    if failure_stage == "audit":
        monkeypatch.setattr(campaign_service, "emit_audit", fail_audit)
    elif failure_stage == "materialization":
        monkeypatch.setattr(CampaignRepository, "materialize_attempt_batch", fail_materialization)
    if failure_stage != "none":
        with pytest.raises(RuntimeError, match="injected"):
            await campaign_stack.service.confirm_release(organization.id, run.id)
        current = await campaign_stack.service.get_campaign(organization.id, campaign.id)
        async with campaign_stack.database.tenant_transaction(organization.id) as tenant:
            current_run = await CampaignRepository(tenant).run_row(run.id)
            if failure_stage == "audit":
                assert current.state is CampaignState.READY
                assert current_run.state == CampaignRunState.PENDING_RELEASE.value
            else:
                assert current.state is CampaignState.RUNNING
                assert current_run.state == CampaignRunState.MATERIALIZING.value
        assert len(await _start_facts(campaign_stack, organization.id)) == (
            0 if failure_stage == "audit" else 1
        )
        monkeypatch.setattr(campaign_service, "emit_audit", original_emit)
        monkeypatch.setattr(CampaignRepository, "materialize_attempt_batch", original_materialize)

    await campaign_stack.service.confirm_release(organization.id, run.id)
    await campaign_stack.service.confirm_release(organization.id, run.id)
    facts = await _start_facts(campaign_stack, organization.id)
    assert len(facts) == 1
    assert facts[0].source_id == run.id
    assert facts[0].target_id == campaign.id
