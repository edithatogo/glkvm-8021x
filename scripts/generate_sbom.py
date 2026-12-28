#!/usr/bin/env python3
"""Generate a deterministic CycloneDX 1.5 JSON SBOM with dependency edges from Cargo.lock."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tomllib
from typing import Any


def build_cyclonedx_sbom(
    lock_path: pathlib.Path, *, root_name: str, version: str
) -> dict[str, Any]:
    """Parse Cargo.lock and emit a sorted, reproducible CycloneDX 1.5 JSON document."""
    data = tomllib.loads(lock_path.read_text(encoding="utf-8"))
    packages = data.get("package", [])
    by_name: dict[str, list[str]] = {}
    for pkg in packages:
        name = str(pkg.get("name", ""))
        ver = str(pkg.get("version", ""))
        if name and ver:
            by_name.setdefault(name, []).append(f"{name}@{ver}")

    components: list[dict[str, Any]] = []
    dependencies: list[dict[str, Any]] = []
    for pkg in packages:
        name = str(pkg.get("name", ""))
        ver = str(pkg.get("version", ""))
        if not name or not ver:
            continue
        bom_ref = f"{name}@{ver}"
        comp: dict[str, Any] = {
            "type": "library",
            "name": name,
            "version": ver,
            "purl": f"pkg:cargo/{name}@{ver}",
            "bom-ref": bom_ref,
        }
        checksum = pkg.get("checksum")
        if isinstance(checksum, str) and checksum:
            comp["hashes"] = [{"alg": "SHA-256", "content": checksum}]
        components.append(comp)

        depends_on: list[str] = []
        for dep in pkg.get("dependencies", []):
            dep_str = str(dep).strip()
            parts = dep_str.split()
            if not parts:
                continue
            dep_name = parts[0]
            if len(parts) >= 2 and parts[1][0:1].isdigit():
                depends_on.append(f"{dep_name}@{parts[1]}")
            elif dep_name in by_name:
                depends_on.append(sorted(by_name[dep_name])[0])
        dependencies.append({"ref": bom_ref, "dependsOn": sorted(set(depends_on))})

    components.sort(key=lambda c: (c["name"], c["version"]))
    dependencies.sort(key=lambda d: d["ref"])
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "component": {
                "type": "application",
                "name": root_name,
                "version": version,
            }
        },
        "components": components,
        "dependencies": dependencies,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate CycloneDX 1.5 SBOM from Cargo.lock")
    parser.add_argument("--lock", default="ipkvm/Cargo.lock", help="Path to Cargo.lock")
    parser.add_argument("--name", default="ipkvm-rs", help="Root component name")
    parser.add_argument("--version", required=True, help="Release version or tag")
    parser.add_argument("--out", required=True, help="Output JSON path")
    args = parser.parse_args(argv)

    sbom = build_cyclonedx_sbom(
        pathlib.Path(args.lock),
        root_name=args.name,
        version=args.version,
    )
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(sbom, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
