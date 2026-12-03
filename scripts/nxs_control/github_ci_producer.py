"""Archived exact-head GitHub check consistency; live review remains independent."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control import closure_authority as authority
from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file

RECEIPT = "github-ci-qualification.json"
EVENTS = ("push", "pull_request")


def repository_name(remote: str) -> str:
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?",
        remote,
    )
    if match is None:
        raise ControlError("invalid GitHub repository identity")
    return match.group(1).lower()


def validate_snapshot(
    raw: dict[str, Any], repo: str, branch: str, candidate: str, number: int
) -> dict[str, Any]:
    """Require latest successful attempts for both events; never grant review."""
    try:
        pr = raw["pr"]
        if (
            pr["number"] != number
            or pr["state"] != "open"
            or pr["head"]["sha"] != candidate
            or pr["head"]["ref"] != branch
            or pr["head"]["repo"]["full_name"].lower() != repo
            or pr["base"]["repo"]["full_name"].lower() != repo
        ):
            raise ControlError("GitHub CI PR identity mismatch")
        entries = raw["workflows"]
        expected = {f"{event}/{workflow}" for event in EVENTS for workflow in authority.WORKFLOWS}
        if set(entries) != expected:
            raise ControlError("GitHub CI workflow set incomplete")
        ids = set()
        count = 0
        for event in EVENTS:
            for workflow, names in authority.WORKFLOWS.items():
                entry = entries[f"{event}/{workflow}"]
                runs = entry["runs"]
                if not isinstance(runs, list) or not 0 < len(runs) < 100:
                    raise ControlError("GitHub CI run history missing or incomplete")
                if any(type(r["id"]) is not int or r["id"] <= 0 for r in runs):
                    raise ControlError("invalid workflow run identity")
                if len({r["id"] for r in runs}) != len(runs):
                    raise ControlError("duplicate workflow run")
                if any(r["head_sha"] != candidate or r["event"] != event for r in runs):
                    raise ControlError("mixed workflow identity")
                run = max(runs, key=lambda r: r["id"])
                if (
                    run["id"] in ids
                    or run["status"] != "completed"
                    or run["conclusion"] != "success"
                    or type(run["run_attempt"]) is not int
                    or run["run_attempt"] < 1
                    or entry["run_id"] != run["id"]
                    or entry["attempt"] != run["run_attempt"]
                    or (
                        event == "pull_request"
                        and number not in {p["number"] for p in run["pull_requests"]}
                    )
                ):
                    raise ControlError("GitHub CI latest attempt not successful or misbound")
                ids.add(run["id"])
                jobs = entry["jobs"]
                if (
                    not isinstance(jobs, list)
                    or len(jobs) != len(names)
                    or {j["name"] for j in jobs} != names
                    or any(
                        j["status"] != "completed"
                        or j["conclusion"] != "success"
                        or j["run_id"] != run["id"]
                        or j["run_attempt"] != run["run_attempt"]
                        or j["head_sha"] != candidate
                        for j in jobs
                    )
                ):
                    raise ControlError("GitHub CI jobs incomplete, failing or misbound")
                count += len(jobs)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ControlError("invalid GitHub CI snapshot") from exc
    return {
        "result": "PASS",
        "scope": "ARCHIVED_CI_CONSISTENCY_NOT_LIVE_AUTHORITY",
        "certification_claim": False,
        "workflow_count": len(expected),
        "job_count": count,
    }


def _identity(directory: Path, phase: str, candidate: str) -> tuple[str, str, int]:
    root = directory.parents[2]
    identity = load_json(_file(directory, "github-exact-head.json"))
    if identity.get("phase") != phase or identity.get("candidate_sha") != candidate:
        raise ControlError("GitHub CI exact-head receipt mismatch")
    number = identity.get("pr")
    if type(number) is not int or number <= 0:
        raise ControlError("GitHub CI PR number missing")
    if not re.fullmatch(r"NXS-P[0-9]{2}", phase) or not re.fullmatch(r"[0-9a-f]{40}", candidate):
        raise ControlError("invalid GitHub CI phase or candidate")
    try:
        committed = json.loads(git(root, "show", f"{candidate}:.nxs/project-state.json"))
        manifest = json.loads(git(root, "show", f"{candidate}:.nxs/phases/{phase}.json"))
        repo = repository_name(committed["repository"]["remote"])
        branch = manifest["branch"]
    except (KeyError, TypeError, ValueError) as exc:
        raise ControlError("invalid committed GitHub CI identity") from exc
    return repo, branch, number


def build_receipt(directory: Path, phase: str, candidate: str, name: str) -> dict[str, Any]:
    if not re.fullmatch(r"runs/github-ci-[A-Za-z0-9_-]+/snapshot\.json", name):
        raise ControlError("invalid GitHub CI archive path")
    path = _file(directory, name)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    repo, branch, number = _identity(directory, phase, candidate)
    result = validate_snapshot(load_json(path), repo, branch, candidate, number)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ControlError("GitHub CI snapshot changed")
    return {
        **result,
        "phase": phase,
        "implementation_commit": candidate,
        "snapshot": name,
        "sha256": digest,
    }


def verify(directory: Path, phase: str, candidate: str) -> dict[str, str]:
    path = _file(directory, RECEIPT)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    receipt = load_json(path)
    name = receipt.get("snapshot")
    if not isinstance(name, str) or receipt != build_receipt(directory, phase, candidate, name):
        raise ControlError("GitHub CI receipt disagrees with raw snapshot")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ControlError("GitHub CI receipt changed")
    return {RECEIPT: digest, name: receipt["sha256"]}


def collect(root: Path, phase: str, candidate: str, archive: Path) -> dict[str, Any]:
    """Read real GitHub API responses into a new archive. Never writes GitHub."""
    directory = root / f".nxs/evidence/{phase}"
    repo, _branch, number = _identity(directory, phase, candidate)
    committed = json.loads(git(root, "show", f"{candidate}:.nxs/project-state.json"))
    if (
        git(root, "rev-parse", "HEAD") != candidate
        or repository_name(committed["repository"]["remote"]) != repo
        or repository_name(git(root, "remote", "get-url", "origin")) != repo
    ):
        raise ControlError("GitHub CI repository or candidate mismatch")
    if archive.parent != directory / "runs" or not re.fullmatch(
        r"github-ci-[A-Za-z0-9_-]+", archive.name
    ):
        raise ControlError("invalid GitHub CI archive")
    if archive.parent.is_symlink() or directory.is_symlink():
        raise ControlError("unsafe GitHub CI archive")
    archive.mkdir(parents=False, exist_ok=False)
    name = str((archive / "snapshot.json").relative_to(directory))
    endpoint = f"repos/{repo}"
    raw: dict[str, Any] = {
        "pr": authority._api(root, f"{endpoint}/pulls/{number}"),
        "workflows": {},
    }
    write_json(archive / "pr.json", raw["pr"])
    for event in EVENTS:
        for workflow in authority.WORKFLOWS:
            runs = authority._items(
                root,
                f"{endpoint}/actions/workflows/{workflow}/runs?head_sha={candidate}&event={event}",
                "workflow_runs",
            )
            write_json(archive / f"{event}-{workflow}-runs.json", {"workflow_runs": runs})
            if not runs:
                raise ControlError("missing exact-candidate workflow")
            run = max(runs, key=lambda item: item["id"])
            jobs = authority._items(
                root,
                f"{endpoint}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs",
                "jobs",
            )
            write_json(archive / f"{event}-{workflow}-jobs.json", {"jobs": jobs})
            raw["workflows"][f"{event}/{workflow}"] = {
                "runs": runs,
                "run_id": run["id"],
                "attempt": run["run_attempt"],
                "jobs": jobs,
            }
    write_json(archive / "snapshot.json", raw)
    if git(root, "rev-parse", "HEAD") != candidate:
        raise ControlError("candidate changed while collecting GitHub CI")
    receipt = build_receipt(directory, phase, candidate, name)
    # Immutable run receipt; operator selects it without overwriting historical receipts.
    write_json(archive / RECEIPT, receipt)
    return receipt
