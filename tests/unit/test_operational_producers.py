"""Explicit synthetic receipts exercise semantic rejection, never external authority."""

import hashlib

import pytest

from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.operational_producers import COMMANDS, RECEIPT, verify


@pytest.fixture
def operational_receipt(tmp_path):
    prefix = "runs/operational-fixture"
    (tmp_path / prefix).mkdir(parents=True)
    outputs = {
        "documentation": ["NXS_DOC_STATUS=PASS\n"],
        "agent_handoff": ["1 passed in 0.03s\n"],
        "toolchain_consistency": ["", "Python 3.14.5\n", "uv 0.11.32 (x86_64-unknown-linux-gnu)\n"],
    }
    entries = {}
    for gate, commands in COMMANDS.items():
        rows = []
        for i, command in enumerate(commands):
            logs = {}
            for stream in ("stdout", "stderr"):
                name = f"{prefix}/{gate}-{i}.{stream}.log"
                raw = outputs[gate][i].encode() if stream == "stdout" else b""
                (tmp_path / name).write_bytes(raw)
                logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
            rows.append({"command": list(command), "exit_code": 0, "logs": logs})
        entries[gate] = {"result": "PASS", "commands": rows}
    write_json(
        tmp_path / RECEIPT,
        {
            "phase": "NXS-P22",
            "implementation_commit": "a" * 40,
            "run_prefix": prefix,
            "assessments": entries,
        },
    )
    return tmp_path


def test_operational_producers(operational_receipt):
    assert len(verify(operational_receipt, "NXS-P22", "a" * 40, set(COMMANDS))) == 11


@pytest.mark.parametrize(
    "kind", ["wrong_command", "failed_exit", "tamper", "false_pass", "stale_sha"]
)
def test_reject_operational_evidence(operational_receipt, kind):
    root = operational_receipt
    doc = load_json(root / RECEIPT)
    row = doc["assessments"]["documentation"]["commands"][0]
    ref = row["logs"]["stdout"]
    if kind == "wrong_command":
        row["command"] = ["true"]
    elif kind == "failed_exit":
        row["exit_code"] = 1
    elif kind in ("tamper", "false_pass"):
        raw = b"NXS_DOC_STATUS=FAIL"
        (root / ref["path"]).write_bytes(raw)
        if kind == "false_pass":
            ref["sha256"] = hashlib.sha256(raw).hexdigest()
    write_json(root / RECEIPT, doc)
    with pytest.raises(ControlError):
        verify(root, "NXS-P22", "b" * 40 if kind == "stale_sha" else "a" * 40, set(COMMANDS))
