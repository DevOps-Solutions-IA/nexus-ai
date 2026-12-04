"""Synthetic live API decisions; no actual owner/reviewer approval is created."""

from __future__ import annotations

from typing import Any

import pytest

from scripts.nxs_control import suspension_authority as auth
from scripts.nxs_control.core import ControlError

SHA = "a" * 40
REQUEST = {"phase": "NXS-P22", "source_commit": SHA, "pr": 7}
DIGEST = auth.request_digest(REQUEST)
MARKER = f"NXS-SUSPENSION-REQUEST-SHA256: {DIGEST}"


@pytest.fixture
def authority_model(lifecycle_repo, monkeypatch):
    model: dict[str, Any] = {
        "owner_comment": MARKER,
        "review_body": MARKER,
        "reviewer": "reviewer",
        "review_state": "APPROVED",
        "review_sha": SHA,
        "owner_permission": "admin",
        "dirty": "",
        "revoked": False,
    }
    monkeypatch.setattr(
        auth,
        "git",
        lambda _, *args: {
            ("rev-parse", "HEAD"): SHA,
            ("status", "--porcelain"): model["dirty"],
            ("remote", "get-url", "origin"): "https://github.com/test/repo.git",
            ("branch", "--show-current"): "feat/test",
        }[args],
    )
    monkeypatch.setattr(
        auth,
        "load_json",
        lambda path: (
            {"ownership": {"owner": "@owner"}}
            if path.name == "github-governance-policy.json"
            else {"repository": {"remote": "https://github.com/test/repo.git"}}
        ),
    )

    def api(_, endpoint):
        if endpoint.endswith("/pulls/7"):
            return {
                "state": "open",
                "head": {"sha": SHA, "ref": "feat/test", "repo": {"full_name": "test/repo"}},
                "base": {"repo": {"full_name": "test/repo"}},
                "commits": 1,
                "user": {"login": "author"},
            }
        if endpoint.endswith("/owner/permission"):
            return {"permission": model["owner_permission"]}
        if endpoint.endswith("/permission"):
            return {"permission": "write"}
        raise AssertionError(endpoint)

    def items(_, endpoint):
        if endpoint.endswith("/comments"):
            records = [{"user": {"login": "owner"}, "body": model["owner_comment"]}]
            if model["revoked"]:
                records.append(
                    {"user": {"login": "owner"}, "body": f"NXS-SUSPENSION-REVOKE-SHA256: {DIGEST}"}
                )
            return records
        if endpoint.endswith("/commits"):
            return [{"sha": SHA, "author": {"login": "author"}, "committer": {"login": "author"}}]
        if endpoint.endswith("/reviews"):
            return [
                {
                    "id": 1,
                    "user": {"login": model["reviewer"]},
                    "state": model["review_state"],
                    "commit_id": model["review_sha"],
                    "body": model["review_body"],
                }
            ]
        raise AssertionError(endpoint)

    monkeypatch.setattr(auth, "_api", api)
    monkeypatch.setattr(auth, "_items", items)
    return model


def test_distinct_owner_and_review(lifecycle_repo, authority_model):
    auth.require_owner_review(lifecycle_repo, REQUEST)


@pytest.mark.parametrize(
    "field,value",
    [
        ("owner_comment", "unrelated"),
        ("review_body", "unrelated"),
        ("reviewer", "owner"),
        ("reviewer", "author"),
        ("review_state", "DISMISSED"),
        ("review_sha", "c" * 40),
        ("owner_permission", "write"),
        ("dirty", " M source.py"),
        ("revoked", True),
    ],
)
def test_authority_rejects(lifecycle_repo, authority_model, field, value):
    authority_model[field] = value
    with pytest.raises(ControlError):
        auth.require_owner_review(lifecycle_repo, REQUEST)


def test_changed_request_cannot_reuse_approval(lifecycle_repo, authority_model):
    with pytest.raises(ControlError, match="missing exact owner authorization"):
        auth.require_owner_review(lifecycle_repo, {**REQUEST, "actor": "different"})
