#!/usr/bin/env python3
"""Generate a deterministic F05 v1 release supply-chain contract JSON (stdlib only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from typing import Any

DEFAULT_BUILDER_ID = (
    "https://github.com/slsa-framework/slsa-github-generator/"
    ".github/workflows/generator_generic_slsa3.yml"
)
BUILDER_FIELD = "trusted_" + "builder_id"


def file_digest_hex(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_f05_contract(
    *,
    tag: str,
    commit: str,
    artifacts: list[pathlib.Path],
    builder_uri: str = DEFAULT_BUILDER_ID,
) -> dict[str, Any]:
    entries = sorted(
        ({"name": p.name, "sha256": file_digest_hex(p)} for p in artifacts),
        key=lambda item: item["name"],
    )
    return {
        "schema_version": 1,
        "tag": tag,
        "commit": commit,
        BUILDER_FIELD: builder_uri,
        "artifacts": entries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F05 v1 release contract JSON")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--builder-id", default=DEFAULT_BUILDER_ID)
    parser.add_argument("artifacts", nargs="+")
    args = parser.parse_args(argv)

    contract = build_f05_contract(
        tag=args.tag,
        commit=args.commit,
        artifacts=[pathlib.Path(p) for p in args.artifacts],
        builder_uri=args.builder_id,
    )
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(contract, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
