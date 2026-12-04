"""Live, fail-closed GitHub authority for a Stage B closure.

No local PASS label or synthetic receipt is trusted as review authority.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json

WORKFLOWS = {
    "ci.yml": {"quality", "state", "docker", "integration", "multiarch"},
    "security.yml": {"source-and-dependencies", "image"},
}


def _api(root: Path, endpoint: str) -> Any:
    executable = shutil.which("gh")
    if executable is None or not endpoint.startswith("repos/"):
        raise ControlError("GitHub CLI or endpoint unavailable")
    # Fixed CLI, explicit host, argument vector and no shell. Endpoints are
    # composed from validated repository, SHA, numeric IDs and login fields.
    try:
        result = subprocess.run(  # noqa: S603
            [str(Path(executable).resolve()), "api", "--hostname", "github.com", endpoint],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        return json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ControlError("GitHub authority unavailable or invalid") from exc


def _items(root: Path, endpoint: str, key: str | None = None) -> list[dict[str, Any]]:
    """Fail closed on a full page instead of silently truncating authority."""
    value = _api(root, endpoint + ("&" if "?" in endpoint else "?") + "per_page=100")
    if key is not None:
        if not isinstance(value, dict):
            raise ControlError("GitHub authority response is not an object")
        value = value.get(key)
    if (
        not isinstance(value, list)
        or len(value) >= 100
        or any(not isinstance(item, dict) for item in value)
    ):
        raise ControlError("GitHub authority response invalid or incomplete")
    return value


def _login(user: Any) -> str:
    if not isinstance(user, dict) or not isinstance(user.get("login"), str):
        raise ControlError("GitHub contributor identity unavailable")
    login = str(user["login"])
    if not re.fullmatch(r"[A-Za-z0-9-]{1,100}", login):
        raise ControlError("invalid GitHub contributor identity")
    return login.lower()


def require_github_authority(root: Path, phase: str, candidate: str) -> None:
    receipt = load_json(root / f".nxs/evidence/{phase}/github-exact-head.json")
    if receipt.get("phase") != phase or receipt.get("candidate_sha") != candidate:
        raise ControlError("GitHub receipt not bound to phase and candidate")
    number = receipt.get("pr")
    if type(number) is not int or number <= 0:
        raise ControlError("GitHub receipt missing PR")
    remote = git(root, "remote", "get-url", "origin")
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?",
        remote,
    )
    if match is None:
        raise ControlError("GitHub origin is not a recognized repository")
    repo = match.group(1)
    # The mutable local origin must not redirect review to a foreign repository.
    # Resolve the identity from the tested candidate, not from a dirty worktree.
    try:
        committed = json.loads(git(root, "show", f"{candidate}:.nxs/project-state.json"))
        canonical = committed["repository"]["remote"]
        committed_origin = re.fullmatch(
            r"(?:https://github\.com/|git@github\.com:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?",
            canonical,
        )
        if committed_origin is None or committed_origin.group(1).lower() != repo.lower():
            raise ControlError("GitHub origin differs from committed repository")
    except (KeyError, TypeError, ValueError) as exc:
        raise ControlError("invalid committed repository identity") from exc
    endpoint = f"repos/{repo}"
    try:
        pr = _api(root, f"{endpoint}/pulls/{number}")
        manifest = load_json(root / f".nxs/phases/{phase}.json")
        if (
            pr["state"] != "open"
            or pr["head"]["sha"] != candidate
            or pr["head"]["ref"] != manifest["branch"]
            or pr["head"]["repo"]["full_name"].lower() != repo.lower()
            or pr["base"]["repo"]["full_name"].lower() != repo.lower()
        ):
            raise ControlError("live PR identity does not match candidate")
        excluded = {_login(pr["user"])}
        commits = _items(root, f"{endpoint}/pulls/{number}/commits")
        if not commits or len(commits) != pr["commits"] or commits[-1]["sha"] != candidate:
            raise ControlError("PR contributor history incomplete or stale")
        for commit in commits:
            excluded.update({_login(commit["author"]), _login(commit["committer"])})
        reviews = _items(root, f"{endpoint}/pulls/{number}/reviews")
        # A comment alone does not revoke an approval; later decisions do.
        latest: dict[str, dict[str, Any]] = {}
        for review in sorted(reviews, key=lambda r: r["id"]):
            if review["state"] in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
                latest[_login(review["user"])] = review
        approved = False
        for login, review in latest.items():
            if login in excluded:
                continue
            permission = _api(root, f"{endpoint}/collaborators/{login}/permission")
            if permission.get("permission") not in {"write", "maintain", "admin"}:
                continue
            if review["state"] == "CHANGES_REQUESTED":
                raise ControlError("independent reviewer requested changes")
            if review["state"] == "APPROVED" and review["commit_id"] == candidate:
                digest_path = root / f".nxs/evidence/{phase}/closure-evidence-digests.json"
                if digest_path.is_symlink() or not digest_path.is_file():
                    raise ControlError("closure evidence receipt unavailable for review")
                digest = hashlib.sha256(digest_path.read_bytes()).hexdigest()
                marker = f"NXS-CLOSURE-EVIDENCE-SHA256: {digest}"
                body = review.get("body")
                if isinstance(body, str) and marker in body.splitlines():
                    approved = True
        if not approved:
            raise ControlError("no independent exact-candidate approval")
        for event in ("push", "pull_request"):
            for workflow, expected in WORKFLOWS.items():
                runs = _items(
                    root,
                    f"{endpoint}/actions/workflows/{workflow}/runs?head_sha={candidate}&event={event}",
                    "workflow_runs",
                )
                if not runs:
                    raise ControlError("missing exact-candidate workflow")
                run = max(runs, key=lambda item: item["id"])
                if (
                    run["head_sha"] != candidate
                    or run["event"] != event
                    or run["status"] != "completed"
                    or run["conclusion"] != "success"
                ):
                    raise ControlError("exact-candidate workflow not successful")
                if event == "pull_request" and number not in {
                    item["number"] for item in run["pull_requests"]
                }:
                    raise ControlError("workflow is not associated with reviewed PR")
                jobs = _items(
                    root,
                    f"{endpoint}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs",
                    "jobs",
                )
                if (
                    len(jobs) != len(expected)
                    or {job["name"] for job in jobs} != expected
                    or any(
                        job["status"] != "completed" or job["conclusion"] != "success"
                        for job in jobs
                    )
                ):
                    raise ControlError("workflow jobs incomplete or failing")
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ControlError("malformed live GitHub authority response") from exc
