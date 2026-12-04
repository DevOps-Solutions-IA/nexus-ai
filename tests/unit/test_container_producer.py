"""Explicit synthetic receipt cases; no external authority is granted."""

import hashlib
import json

import pytest

from scripts.nxs_control.container_producer import _commands, _identity, verify
from scripts.nxs_control.core import ControlError, load_json, write_json

CANDIDATE = "a" * 40
IMAGE = "sha256:" + "b" * 64


@pytest.fixture
def receipt(tmp_path):
    tag = _identity(CANDIDATE, "amd64", "fixture")
    info = {"Id": IMAGE, "Architecture": "amd64", "Os": "linux", "Config": {"User": "65532:65532"}}
    scan = {
        "Metadata": {"ImageID": IMAGE},
        "ArtifactType": "container_image",
        "Results": [
            {"Class": "os-pkgs", "Type": "wolfi"},
            {"Class": "lang-pkgs", "Type": "python-pkg"},
        ],
    }
    outputs = ["build completed", json.dumps(info), "x86_64 65532 65532", json.dumps(scan)]
    rows = []
    for i, (cmd, out) in enumerate(zip(_commands(tag, "amd64", IMAGE), outputs, strict=True)):
        logs = {}
        for stream in ("stdout", "stderr"):
            name = f"{i}.{stream}.log"
            raw = out.encode() if stream == "stdout" else b""
            (tmp_path / name).write_bytes(raw)
            logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
        rows.append({"command": list(cmd), "exit_code": 0, "logs": logs})
    write_json(
        tmp_path / "receipt.json",
        {
            "phase": "NXS-P22",
            "implementation_commit": CANDIDATE,
            "architecture": "amd64",
            "run_id": "fixture",
            "image": IMAGE,
            "tag": tag,
            "commands": rows,
            "result": "PASS",
        },
    )
    return tmp_path


def test_valid(receipt):
    assert len(verify(receipt, "NXS-P22", CANDIDATE, "amd64")) == 9


@pytest.mark.parametrize(
    "kind",
    [
        "wrong_image",
        "root",
        "empty_scan",
        "missing_python",
        "finding",
        "wrong_scan_image",
        "wrong_command",
        "bad_exit",
        "tamper",
    ],
)
def test_reject(receipt, kind):
    doc = load_json(receipt / "receipt.json")
    rows = doc["commands"]
    if kind == "wrong_command":
        rows[3]["command"] = ["true"]
    elif kind == "bad_exit":
        rows[3]["exit_code"] = 1
    elif kind == "root":
        name = "2.stdout.log"
        raw = b"x86_64 0 0"
        (receipt / name).write_bytes(raw)
        rows[2]["logs"]["stdout"]["sha256"] = hashlib.sha256(raw).hexdigest()
    else:
        i = 1 if kind == "wrong_image" else 3
        name = f"{i}.stdout.log"
        obj = load_json(receipt / name)
        if kind == "wrong_image":
            obj["Id"] = "sha256:" + "c" * 64
        elif kind == "empty_scan":
            obj["Results"] = []
        elif kind == "missing_python":
            obj["Results"].pop()
        elif kind == "finding":
            obj["Results"][0]["Vulnerabilities"] = [{"Severity": "HIGH"}]
        else:
            obj["Metadata"]["ImageID"] = "sha256:" + "c" * 64
        raw = json.dumps(obj).encode()
        (receipt / name).write_bytes(raw)
        if kind != "tamper":
            rows[i]["logs"]["stdout"]["sha256"] = hashlib.sha256(raw).hexdigest()
    write_json(receipt / "receipt.json", doc)
    with pytest.raises(ControlError):
        verify(receipt, "NXS-P22", CANDIDATE, "amd64")
