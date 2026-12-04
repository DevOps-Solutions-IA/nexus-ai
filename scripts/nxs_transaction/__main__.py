"""Explicit journal inspection and recovery; never edits a lifecycle decision."""

from __future__ import annotations

import argparse
import json
import sys

from scripts.nxs_control import transaction as tx
from scripts.nxs_control.core import ControlError, repository_root


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("status", "recover"))
    parser.add_argument("--expected-id")
    args = parser.parse_args(argv)
    try:
        root = repository_root()
        if args.operation == "recover":
            if not args.expected_id:
                raise ControlError("recovery requires explicit expected transaction identity")
            result = tx.recover(root, expected_id=args.expected_id)
            print(json.dumps({"result": "RECOVERED" if result else "NO_PENDING_TRANSACTION"}))
            return 0
        with tx.fence(root, recovery=True, shared=True) as directory:
            raw = tx._read(directory / "intent.json")
            if raw is None:
                print(json.dumps({"state": "CLEAR"}))
            else:
                record = json.loads(raw)
                print(
                    json.dumps(
                        {
                            "state": "PENDING",
                            "id": record["id"],
                            "root": record["root"],
                            "head": record["head"],
                        }
                    )
                )
        return 0
    except (ControlError, OSError, KeyError, ValueError, TypeError) as exc:
        print(json.dumps({"result": "BLOCK", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
