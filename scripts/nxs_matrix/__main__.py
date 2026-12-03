"""Assemble a candidate matrix and receipt without closing or approving a phase."""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

from scripts.nxs_control import transaction as tx
from scripts.nxs_control.closure_evidence import require_candidate_tree, require_local_evidence
from scripts.nxs_control.core import ControlError, git, load_json, repository_root, write_json
from scripts.nxs_control.evidence_integrity import RECEIPT, assemble_matrix, seal
from scripts.nxs_control.transaction_scope import controlled


@controlled(write=True)
def record_matrix(root: Path, phase: str) -> dict[str, Any]:
    candidate = git(root, "rev-parse", "HEAD")
    require_candidate_tree(root, phase, candidate)
    directory = root / f".nxs/evidence/{phase}"
    manifest = load_json(root / f".nxs/phases/{phase}.json")
    if manifest["status"] != "VALIDATING":
        raise ControlError("matrix recording requires VALIDATING phase")
    mandatory = manifest["mandatory_gates"]
    matrix = assemble_matrix(
        phase, candidate, mandatory, load_json(directory / "gate-assessments.json")
    )
    require_local_evidence(
        phase,
        candidate,
        mandatory,
        load_json(directory / "quality-gates.json"),
        matrix,
        load_json(directory / "tests.json"),
    )
    receipt = seal(directory, phase, candidate, matrix_override=matrix)
    # Previous pointer records are retained. The closure reader rejects incomplete
    # publication or mismatched digests; crash-safe shared journaling is separate.
    history = directory / "runs"
    history.mkdir(parents=True, exist_ok=True)
    archive = Path(tempfile.mkdtemp(prefix="matrix-", dir=history))
    for filename, document in (("quality-matrix.json", matrix), (RECEIPT, receipt)):
        target = directory / filename
        if target.is_symlink():
            raise ControlError("matrix pointer cannot be a symlink")
        if target.exists():
            shutil.copy2(target, archive / f"previous-{filename}")
        tx._replace(archive / filename, tx._encode(document))
        write_json(target, document)
    return matrix


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True)
    args = parser.parse_args()
    try:
        matrix = record_matrix(repository_root(), args.phase)
    except ControlError as exc:
        print(f"NXS MATRIX BLOCK: {exc}")
        return 2
    print(f"NXS MATRIX RECORDED: {matrix['mandatory_gate_count']} assessed controls; not closure")
    return 0


if __name__ == "__main__":
    sys.exit(main())
