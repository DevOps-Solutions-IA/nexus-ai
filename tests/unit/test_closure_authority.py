"""Tests use synthetic API responses; never create an actual GitHub approval."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.nxs_control import closure_authority as authority
from scripts.nxs_control.core import ControlError, write_json

SHA = "a" * 40
PHASE = "NXS-P01"


@pytest.fixture
def live_model(lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    directory = lifecycle_repo / ".nxs/evidence" / PHASE
    directory.mkdir(parents=True, exist_ok=True)
    write_json(
        directory / "github-exact-head.json", {"phase": PHASE, "candidate_sha": SHA, "pr": 7}
    )
    receipt = directory / "closure-evidence-digests.json"
    receipt.write_bytes(b"synthetic receipt")
    digest = hashlib.sha256(receipt.read_bytes()).hexdigest()
    model: dict[str, Any] = {
        "review_body": f"NXS-CLOSURE-EVIDENCE-SHA256: {digest}",
        "head": SHA,
        "reviewer": "reviewer",
        "review_sha": SHA,
        "review_state": "APPROVED",
        "permission": "write",
        "conclusion": "success",
        "job_status": "success",
        "pr_number": 7,
    }
    model["origin"] = "https://github.com/test/repo.git"
    model["committed_origin"] = "git@github.com:test/repo.git"

    def fake_git(_root: Path, *args: str) -> str:
        if args == ("remote", "get-url", "origin"):
            return str(model["origin"])
        if args == ("show", f"{SHA}:.nxs/project-state.json"):
            return json.dumps({"repository": {"remote": model["committed_origin"]}})
        raise AssertionError(args)

    monkeypatch.setattr(authority, "git", fake_git)

    def api(_root: Path, endpoint: str) -> Any:
        if endpoint.endswith("/pulls/7"):
            return {
                "state": "open",
                "head": {
                    "sha": model["head"],
                    "ref": "feat/nxs-p01-backend-core",
                    "repo": {"full_name": "test/repo"},
                },
                "base": {"repo": {"full_name": "test/repo"}},
                "user": {"login": "author"},
                "commits": 1,
            }
        if "/commits?" in endpoint:
            return [{"sha": SHA, "author": {"login": "author"}, "committer": {"login": "author"}}]
        if "/reviews?" in endpoint:
            return [
                {
                    "id": 1,
                    "user": {"login": model["reviewer"]},
                    "state": model["review_state"],
                    "commit_id": model["review_sha"],
                    "body": model["review_body"],
                }
            ]
        if endpoint.endswith("/permission"):
            return {"permission": model["permission"]}
        if "/workflows/" in endpoint:
            event = "pull_request" if "event=pull_request" in endpoint else "push"
            return {
                "workflow_runs": [
                    {
                        "id": 1 if "ci.yml" in endpoint else 2,
                        "head_sha": SHA,
                        "event": event,
                        "status": "completed",
                        "conclusion": model["conclusion"],
                        "run_attempt": 1,
                        "pull_requests": [{"number": model["pr_number"]}],
                    }
                ]
            }
        if "/jobs?" in endpoint:
            workflow = "ci.yml" if "/runs/1/" in endpoint else "security.yml"
            return {
                "jobs": [
                    {"name": name, "status": "completed", "conclusion": model["job_status"]}
                    for name in authority.WORKFLOWS[workflow]
                ]
            }
        raise AssertionError(endpoint)

    monkeypatch.setattr(authority, "_api", api)
    return model


def test_fresh_independent_authority(lifecycle_repo: Path, live_model: dict[str, Any]) -> None:
    authority.require_github_authority(lifecycle_repo, PHASE, SHA)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("head", "b" * 40),
        ("reviewer", "author"),
        ("review_sha", "b" * 40),
        ("review_state", "DISMISSED"),
        ("review_state", "CHANGES_REQUESTED"),
        ("permission", "read"),
        ("conclusion", "failure"),
        ("job_status", "failure"),
        ("pr_number", 8),
        ("review_body", "approval without receipt digest"),
        ("review_body", "NXS-CLOSURE-EVIDENCE-SHA256: " + "0" * 64),
    ],
)
def test_rejects_invalid_authority(
    lifecycle_repo: Path, live_model: dict[str, Any], field: str, value: Any
) -> None:
    live_model[field] = value
    with pytest.raises(ControlError):
        authority.require_github_authority(lifecycle_repo, PHASE, SHA)


def test_redirected_origin_rejected_before_api(lifecycle_repo, live_model, monkeypatch):
    live_model["committed_origin"] = "https://github.com/canonical/nexus.git"

    def forbidden_api(*args):
        raise AssertionError("foreign repository API was queried")

    monkeypatch.setattr(authority, "_api", forbidden_api)
    with pytest.raises(ControlError, match="committed repository"):
        authority.require_github_authority(lifecycle_repo, PHASE, SHA)
