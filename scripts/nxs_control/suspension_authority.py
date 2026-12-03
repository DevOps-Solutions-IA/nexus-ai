"""Live owner/reviewer authorization for suspension requests.

No offline fallback. An owner's custody attestation is not a process inventory;
operational admission additionally needs a qualified independent custody verifier.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.closure_authority import _api, _items, _login
from scripts.nxs_control.core import ControlError, git, load_json


def require_owner_review(root: Path, request: dict[str, Any]) -> None:
    """Require distinct live decisions identifying the exact immutable request."""
    digest = request_digest(request)
    phase, candidate, number = request.get("phase"), request.get("source_commit"), request.get("pr")
    if (
        not isinstance(phase, str)
        or not re.fullmatch(r"NXS-P[0-9]{2}", phase)
        or not isinstance(candidate, str)
        or not re.fullmatch(r"[0-9a-f]{40}", candidate)
        or type(number) is not int
        or number <= 0
    ):
        raise ControlError("invalid suspension authorization identity")
    if git(root, "rev-parse", "HEAD") != candidate or git(root, "status", "--porcelain"):
        raise ControlError("suspension requires exact clean source")
    policy_path = ".nxs/github-governance-policy.json"
    policy = load_json(root / policy_path)
    owner = str(policy["ownership"]["owner"]).removeprefix("@").lower()
    if not re.fullmatch(r"[a-z0-9-]{1,100}", owner):
        raise ControlError("invalid configured owner")
    # Explicit repository identity from committed policy/state and actual origin.
    state = load_json(root / ".nxs/project-state.json")
    remote = git(root, "remote", "get-url", "origin")

    def repo_name(url: str) -> str:
        match = re.fullmatch(
            r"(?:https://github\.com/|git@github\.com:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?",
            url,
        )
        if not match:
            raise ControlError("unrecognized suspension repository")
        return match.group(1).lower()

    repo = repo_name(remote)
    if repo != repo_name(state["repository"]["remote"]):
        raise ControlError("suspension origin does not match committed repository")
    ep = f"repos/{repo}"
    marker = f"NXS-SUSPENSION-REQUEST-SHA256: {digest}"
    try:
        pr = _api(root, f"{ep}/pulls/{number}")
        if (
            pr["state"] != "open"
            or pr["head"]["sha"] != candidate
            or pr["head"]["ref"] != git(root, "branch", "--show-current")
            or pr["head"]["repo"]["full_name"].lower() != repo
            or pr["base"]["repo"]["full_name"].lower() != repo
        ):
            raise ControlError("suspension PR identity mismatch")
        owner_permission = _api(root, f"{ep}/collaborators/{owner}/permission")
        if owner_permission.get("permission") != "admin":
            raise ControlError("configured owner is not an administrator")
        comments = _items(root, f"{ep}/issues/{number}/comments")
        approvals = [
            c
            for c in comments
            if _login(c["user"]) == owner and marker in str(c.get("body", "")).splitlines()
        ]
        if not approvals:
            raise ControlError("missing exact owner authorization")
        # Any later owner revocation of the same request defeats the approval.
        revocation = f"NXS-SUSPENSION-REVOKE-SHA256: {digest}"
        if any(
            _login(c["user"]) == owner and revocation in str(c.get("body", "")).splitlines()
            for c in comments
        ):
            raise ControlError("owner authorization revoked")
        commits = _items(root, f"{ep}/pulls/{number}/commits")
        if not commits or len(commits) != pr["commits"] or commits[-1]["sha"] != candidate:
            raise ControlError("incomplete contributor history")
        excluded = {owner, _login(pr["user"])}
        for item in commits:
            excluded.update({_login(item["author"]), _login(item["committer"])})
        latest = {}
        for review in sorted(_items(root, f"{ep}/pulls/{number}/reviews"), key=lambda r: r["id"]):
            if review["state"] in {"APPROVED", "DISMISSED", "CHANGES_REQUESTED"}:
                latest[_login(review["user"])] = review
        accepted = False
        for login, review in latest.items():
            if login in excluded:
                continue
            permission = _api(root, f"{ep}/collaborators/{login}/permission")
            if permission.get("permission") not in {"write", "maintain", "admin"}:
                continue
            if review["state"] == "CHANGES_REQUESTED":
                raise ControlError("suspension reviewer requested changes")
            if (
                review["state"] == "APPROVED"
                and review["commit_id"] == candidate
                and marker in str(review.get("body", "")).splitlines()
            ):
                accepted = True
        if not accepted:
            raise ControlError("missing independent suspension authorization")
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ControlError("malformed suspension authority response") from exc


def request_digest(request: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(request, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()
