"""Offline native archive inventory and aggregate candidate; never authorizes publication."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import tarfile
from typing import Any

MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
MAX_JSON_BYTES = 16 * 1024 * 1024
CONTEXT_ENV = {
    "repository": "GITHUB_REPOSITORY",
    "commit": "GITHUB_SHA",
    "tag": "GITHUB_REF_NAME",
    "workflow_ref": "GITHUB_WORKFLOW_REF",
    "workflow_sha": "GITHUB_WORKFLOW_SHA",
    "run_id": "GITHUB_RUN_ID",
    "run_attempt": "GITHUB_RUN_ATTEMPT",
}


def file_record(path: pathlib.Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular artifact file")
    size = path.stat().st_size
    if not 0 < size <= MAX_ARTIFACT_BYTES:
        raise ValueError("artifact size out of bounds")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"name": path.name, "sha256": digest, "size_bytes": size}


def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant: {value}")


def read_json(path: pathlib.Path) -> dict[str, Any]:
    if file_record(path)["size_bytes"] > MAX_JSON_BYTES:
        raise ValueError("JSON size out of bounds")
    result = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=strict_pairs,
        parse_constant=reject_constant,
    )
    if not isinstance(result, dict):
        raise ValueError("expected JSON object")
    return result


def write_json(path: pathlib.Path, value: dict[str, Any]) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def validate_context(context: dict[str, str]) -> None:
    if set(context) != set(CONTEXT_ENV):
        raise ValueError("incomplete workflow context")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", context["repository"]):
        raise ValueError("invalid repository")
    if not re.fullmatch(r"v[0-9][A-Za-z0-9._+-]{0,63}", context["tag"]):
        raise ValueError("invalid release tag")
    if not re.fullmatch(r"[a-f0-9]{40}", context["commit"]) or context["commit"] == "0" * 40:
        raise ValueError("invalid source commit")
    if context["workflow_sha"] != context["commit"]:
        raise ValueError("workflow/source mismatch")
    expected = f"{context['repository']}/.github/workflows/release.yml@refs/tags/{context['tag']}"
    if context["workflow_ref"] != expected:
        raise ValueError("unexpected signing workflow declaration")
    for key in ("run_id", "run_attempt"):
        if not re.fullmatch(r"[1-9][0-9]{0,19}", context[key]):
            raise ValueError("invalid run identity")


def validate_target(target: str) -> None:
    if not re.fullmatch(r"[a-z0-9_]+(?:-[a-z0-9_]+){2,5}", target):
        raise ValueError("invalid target triple")


def archive_member(path: pathlib.Path, target: str) -> dict[str, Any]:
    expected = "ipkvm.exe" if "-windows-" in target else "ipkvm"
    with tarfile.open(path, "r:gz") as archive:
        member = archive.next()
        if (
            member is None
            or not member.isfile()
            or member.name != expected
            or not 0 < member.size <= MAX_ARTIFACT_BYTES
        ):
            raise ValueError("unexpected archive member")
        stream = archive.extractfile(member)
        if stream is None:
            raise ValueError("archive member unavailable")
        # Read the member stream, rather than a file descriptor for the archive.
        hasher = hashlib.sha256()
        with stream:
            while chunk := stream.read(65536):
                hasher.update(chunk)
        digest = hasher.hexdigest()
        if archive.next() is not None:
            raise ValueError("unexpected extra archive member")
        return {"name": member.name, "size_bytes": member.size, "sha256": digest}


def build_receipt(directory: pathlib.Path, target: str, context: dict[str, str]) -> dict[str, Any]:
    validate_context(context)
    validate_target(target)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("expected target directory")
    stem = f"ipkvm-{context['tag']}-{target}"
    archive = directory / f"{stem}.tar.gz"
    source = directory / f"{stem}.source-lock.cdx.json"
    if read_json(source).get("bomFormat") != "CycloneDX":
        raise ValueError("expected source-lock CycloneDX inventory")
    return {
        "schema_version": 1,
        "profile": "native_archive_candidate_v1",
        "target": target,
        "context": dict(context),
        "archive": file_record(archive),
        "member": archive_member(archive, target),
        "source_lock_inventory": file_record(source),
        "built_package_inventory": "pending",
        "provenance_status": "unverified",
        "claim_boundary": "Archive member bytes and declared workflow identity only",
    }


def required_targets(registry: dict[str, Any]) -> list[str]:
    targets = [
        item["triple"]
        for item in registry["targets"]
        if item["scope"] == "host_cli_mcp"
        and item["tier"] == "primary"
        and item["moscow"] == "Must"
    ]
    if not targets or len(targets) != len(set(targets)):
        raise ValueError("empty or duplicate required target declaration")
    for target in targets:
        validate_target(target)
    return sorted(targets)


def aggregate(
    incoming: pathlib.Path, registry_path: pathlib.Path, context: dict[str, str]
) -> dict[str, Any]:
    validate_context(context)
    expected = required_targets(read_json(registry_path))
    if incoming.is_symlink() or not incoming.is_dir():
        raise ValueError("expected artifact input directory")
    targets: dict[str, dict[str, Any]] = {}
    for directory in sorted(incoming.iterdir()):
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError("unexpected artifact input")
        manifest = directory / "target.json"
        claimed = read_json(manifest)
        target = claimed["target"]
        if target not in expected or target in targets:
            raise ValueError("unexpected or duplicate target")
        actual = build_receipt(directory, target, context)
        names = {actual["archive"]["name"], actual["source_lock_inventory"]["name"], "target.json"}
        if {p.name for p in directory.iterdir()} != names or claimed != actual:
            raise ValueError("target receipt or artifact set mismatch")
        targets[target] = {**actual, "receipt": file_record(manifest)}
    return {
        "schema_version": 1,
        "profile": "native_archive_aggregate_candidate_v1",
        "context": dict(context),
        "platform_registry": file_record(registry_path),
        "required_targets": expected,
        "missing_targets": sorted(set(expected) - targets.keys()),
        "targets": [targets[key] for key in sorted(targets)],
        "publication": {"authorized": False, "status": "held"},
        "open_gates": [
            "central_native_f05_profile",
            "immutable_transport",
            "built_package_inventory_and_audit",
            "independent_provenance_verification",
            "independent_rebuild",
            "Q06_and_Q07",
            "release_authorization",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    target = sub.add_parser("target")
    target.add_argument("--directory", type=pathlib.Path, required=True)
    target.add_argument("--target", required=True)
    combined = sub.add_parser("aggregate")
    combined.add_argument("--incoming", type=pathlib.Path, required=True)
    combined.add_argument("--registry", type=pathlib.Path, required=True)
    combined.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    context = {key: os.environ[name] for key, name in CONTEXT_ENV.items()}
    if args.command == "target":
        write_json(
            args.directory / "target.json", build_receipt(args.directory, args.target, context)
        )
    else:
        write_json(args.out, aggregate(args.incoming, args.registry, context))


if __name__ == "__main__":
    main()
