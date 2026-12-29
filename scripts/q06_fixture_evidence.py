"""Produce non-executable packaging evidence; never qualify an application or release."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import pathlib
import platform
import tarfile
import zipfile
from typing import Any

PRIMARY_IDS = frozenset(
    {
        "linux-x64-gnu",
        "linux-arm64-gnu",
        "linux-x64-musl",
        "linux-arm64-musl",
        "macos-x64",
        "macos-arm64",
        "windows-x64-msvc",
        "windows-arm64-msvc",
    }
)
MEMBER = "fixture.txt"
PAYLOAD = b"Q06 inert packaging evidence; not executable.\n"


def primary_targets(registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in registry["targets"]:
        if (row["scope"], row["tier"], row["moscow"]) != ("host_cli_mcp", "primary", "Must"):
            continue
        ident = row["target_id"]
        if ident not in PRIMARY_IDS or ident in result:
            raise ValueError("unexpected or duplicate primary target")
        result[ident] = row
    if result.keys() != PRIMARY_IDS:
        raise ValueError("incomplete primary target registry")
    return result


def inert_archive(path: pathlib.Path, *, windows: bool) -> bytes:
    if windows:
        with zipfile.ZipFile(path, "x") as archive:
            archive.writestr(zipfile.ZipInfo(MEMBER), PAYLOAD)
        with zipfile.ZipFile(path, "r") as archive:
            if archive.namelist() != [MEMBER]:
                raise ValueError("unexpected fixture members")
            return archive.read(MEMBER)
    with (
        path.open("xb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed,
        tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as archive,
    ):
        member = tarfile.TarInfo(MEMBER)
        member.size = len(PAYLOAD)
        member.mode = 0o644
        archive.addfile(member, io.BytesIO(PAYLOAD))
    with tarfile.open(path, "r:gz") as archive:
        if archive.getnames() != [MEMBER]:
            raise ValueError("unexpected fixture members")
        stream = archive.extractfile(MEMBER)
        if stream is None:
            raise ValueError("fixture member unavailable")
        with stream:
            return stream.read()


def stage_fixture(registry: pathlib.Path, target_id: str, out: pathlib.Path) -> dict[str, Any]:
    registry_bytes = registry.read_bytes()
    row = primary_targets(json.loads(registry_bytes))[target_id]
    out.mkdir()
    windows = row["os"] == "windows"
    suffix = ".zip" if windows else ".tar.gz"
    path = out / f"q06-inert-{target_id}{suffix}"
    payload = inert_archive(path, windows=windows)
    if payload != PAYLOAD:
        raise ValueError("fixture payload mismatch")
    data = path.read_bytes()
    system = platform.system().lower()
    system = "macos" if system == "darwin" else system
    machine = platform.machine().lower()
    machine = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
    libc, libc_version = platform.libc_ver()
    # GitHub-hosted runner image metadata uses case-sensitive mixed-case names.
    record = {
        "schema_version": 1,
        "evidence_class": "inert_archive_fixture_only",
        "target_id": target_id,
        "target_triple": row["triple"],
        "expected_runner": row["runner"]["label"],
        "registry_sha256": hashlib.sha256(registry_bytes).hexdigest(),
        "host": {
            "os": system,
            "arch": machine,
            "python": platform.python_version(),
            "libc_reported": libc or None,
            "libc_version_reported": libc_version or None,
            "runner_image": os.environ.get("ImageOS"),  # noqa: SIM112
            "runner_image_version": os.environ.get("ImageVersion"),  # noqa: SIM112
        },
        "host_identity_matches": system == row["os"] and machine == row["arch"],
        "source_commit": os.environ.get("GITHUB_SHA"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "workflow_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "archive": {
            "name": path.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        },
        "member": MEMBER,
        "member_sha256": hashlib.sha256(payload).hexdigest(),
        "inert_payload_verified": True,
        "native_runtime_qualified": False,
        "musl_runtime_qualified": False,
        "application_lifecycle_qualified": False,
        "publication_authorized": False,
        "disposition": "held",
    }
    with (out / "receipt.json").open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=pathlib.Path, required=True)
    parser.add_argument("--target", choices=sorted(PRIMARY_IDS), required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--runner", required=True)
    args = parser.parse_args()
    receipt = stage_fixture(args.registry, args.target, args.out)
    if receipt["expected_runner"] != args.runner or not receipt["host_identity_matches"]:
        raise SystemExit("fixture host or runner mismatch; no qualification")


if __name__ == "__main__":
    main()
