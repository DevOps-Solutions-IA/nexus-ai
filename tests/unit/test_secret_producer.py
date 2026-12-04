"""Synthetic receipt consistency tests only."""

import hashlib

import pytest

from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.secret_producer import (
    MODULE,
    MODULE_SUM,
    RECEIPT,
    VERSION,
    _commands,
    verify,
)


@pytest.fixture
def receipt(tmp_path):
    prefix = "runs/secret-fixture"
    (tmp_path / prefix).mkdir(parents=True)
    binary = "/test/bin/gitleaks"
    outputs = [
        (f"\tmod\t{MODULE}\t{VERSION}\t{MODULE_SUM}\n", ""),
        ("8.28.0\n", ""),
        ("3\n", ""),
        (
            "commit:"
            + "a" * 40
            + "\nfile1\ncommit:"
            + "b" * 40
            + "\ncommit:"
            + "c" * 40
            + "\nfile2\n",
            "",
        ),
        ("", "INF 2 commits scanned.\nINF no leaks found\n"),
    ]
    rows = []
    for i, (command, result) in enumerate(zip(_commands(binary), outputs, strict=True)):
        logs = {}
        for stream, value in zip(("stdout", "stderr"), result, strict=True):
            path = f"{prefix}/{i}.{stream}.log"
            raw = value.encode()
            (tmp_path / path).write_bytes(raw)
            logs[stream] = {"path": path, "sha256": hashlib.sha256(raw).hexdigest()}
        rows.append({"command": list(command), "exit_code": 0, "logs": logs})
    write_json(
        tmp_path / RECEIPT,
        {
            "phase": "NXS-P22",
            "implementation_commit": "a" * 40,
            "run_prefix": prefix,
            "binary": binary,
            "binary_sha256": "b" * 64,
            "commands": rows,
            "result": "PASS",
        },
    )
    return tmp_path


def test_secret_receipt(receipt):
    assert len(verify(receipt, "NXS-P22", "a" * 40)) == 11


@pytest.mark.parametrize(
    "kind", ["wrong_version", "partial_history", "false_pass", "exit", "command", "tamper"]
)
def test_reject_secret_receipt(receipt, kind):
    doc = load_json(receipt / RECEIPT)
    rows = doc["commands"]
    if kind == "exit":
        rows[4]["exit_code"] = 1
    elif kind == "command":
        rows[4]["command"] = ["true"]
    else:
        i, stream, value = {
            "wrong_version": (1, "stdout", "8.1.0"),
            "partial_history": (4, "stderr", "INF 1 commits scanned.\nINF no leaks found"),
            "false_pass": (4, "stderr", "INF 2 commits scanned.\nWARN leaks found"),
            "tamper": (4, "stderr", "altered"),
        }[kind]
        ref = rows[i]["logs"][stream]
        raw = value.encode()
        (receipt / ref["path"]).write_bytes(raw)
        if kind != "tamper":
            ref["sha256"] = hashlib.sha256(raw).hexdigest()
    write_json(receipt / RECEIPT, doc)
    with pytest.raises(ControlError):
        verify(receipt, "NXS-P22", "a" * 40)
