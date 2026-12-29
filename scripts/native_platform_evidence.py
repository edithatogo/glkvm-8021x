"""Build and observe native CLI contracts without device interactions or publication."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import platform
import re
import shutil
import struct
import subprocess
import time
import tomllib
from datetime import UTC, datetime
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
INPUT_PATHS = (
    "conductor/platform-targets.json",
    "ipkvm/Cargo.toml",
    "ipkvm/Cargo.lock",
    "ipkvm/rust-toolchain.toml",
    "ipkvm/tests/stdio_contract.rs",
    "ipkvm/tests/device_list_contract.rs",
    "ipkvm/schemas/device-list-result-v1.json",
    ".github/workflows/native-platforms.yml",
    "scripts/native_platform_evidence.py",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def save_receipt(out: pathlib.Path, receipt: dict[str, Any]) -> None:
    pending = out / "receipt.pending.json"
    pending.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    pending.replace(out / "receipt.json")


def inspect_elf(data: bytes) -> dict[str, Any]:
    if len(data) < 64 or data[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError("expected a complete little-endian ELF64 header")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
    _, kind, machine, version, _, offset, _, _, size, entry_size, count, *_ = header
    if kind not in (2, 3) or version != 1 or size != 64 or entry_size != 56:
        raise ValueError("unsupported ELF executable metadata")
    if not 0 < count < 65535 or offset < 64 or offset + count * entry_size > len(data):
        raise ValueError("incomplete or unsupported ELF program headers")
    interpreter = False
    needed = 0
    loadable = False
    for index in range(count):
        entry = struct.unpack_from("<IIQQQQQQ", data, offset + index * entry_size)
        segment, _, start, _, _, length, _, _ = entry
        loadable |= segment == 1
        interpreter |= segment == 3
        if segment != 2:
            continue
        if length < 16 or length % 16 or start + length > len(data):
            raise ValueError("incomplete ELF dynamic segment")
        for position in range(start, start + length, 16):
            tag, _ = struct.unpack_from("<qQ", data, position)
            if tag == 0:
                break
            needed += tag == 1
        else:
            raise ValueError("unterminated ELF dynamic segment")
    if not loadable:
        raise ValueError("ELF has no loadable segment")
    return {
        "format": "ELF64",
        "machine": machine,
        "has_interpreter": interpreter,
        "needed_entries": needed,
        "static_linkage_observed": not interpreter and needed == 0,
    }


def inspect_binary(data: bytes, os_name: str, arch: str) -> dict[str, Any]:
    if os_name == "linux":
        result = inspect_elf(data)
        expected = {"x86_64": 62, "aarch64": 183}
    elif os_name == "windows":
        if len(data) < 64 or data[:2] != b"MZ":
            raise ValueError("expected a PE executable")
        offset = struct.unpack_from("<I", data, 60)[0]
        if offset < 64 or offset + 24 > len(data) or data[offset : offset + 4] != b"PE\0\0":
            raise ValueError("incomplete PE header")
        result = {"format": "PE", "machine": struct.unpack_from("<H", data, offset + 4)[0]}
        expected = {"x86_64": 0x8664, "aarch64": 0xAA64}
    elif os_name == "macos":
        if len(data) < 32 or data[:4] != b"\xcf\xfa\xed\xfe":
            raise ValueError("expected a thin little-endian Mach-O64 executable")
        result = {"format": "Mach-O64", "machine": struct.unpack_from("<I", data, 4)[0]}
        expected = {"x86_64": 0x01000007, "aarch64": 0x0100000C}
    else:
        raise ValueError("unsupported evidence operating system")
    if result["machine"] != expected.get(arch):
        raise ValueError("binary architecture does not match the native target")
    return {**result, "arch": arch}


def prepare(root: pathlib.Path, target_id: str, runner: str, out: pathlib.Path) -> dict[str, Any]:
    registry = json.loads((root / INPUT_PATHS[0]).read_bytes())
    rows = [
        row
        for row in registry["targets"]
        if (row["scope"], row["tier"], row["moscow"]) == ("host_cli_mcp", "primary", "Must")
    ]
    if len(rows) != 8 or {row["target_id"] for row in rows} != PRIMARY_IDS:
        raise ValueError("the complete eight-target primary registry is required")
    row = next(row for row in rows if row["target_id"] == target_id)
    if runner != row["runner"]["label"]:
        raise ValueError("runner does not match the canonical target registry")
    toolchain = tomllib.loads((root / "ipkvm/rust-toolchain.toml").read_text(encoding="utf-8"))
    channel = toolchain["toolchain"]["channel"]
    if not isinstance(channel, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", channel):
        raise ValueError("unsupported repository toolchain channel")
    os_name = platform.system().lower()
    os_name = "macos" if os_name == "darwin" else os_name
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
    libc, libc_version = platform.libc_ver()
    receipt = {
        "schema_version": 1,
        "record_type": "q06_native_build_and_no_device_smoke",
        "observed_at_utc": datetime.now(UTC).isoformat(),
        "receipt_state": "prepared",
        "target": {key: row[key] for key in ("target_id", "triple", "os", "arch", "libc")},
        "runner": runner,
        "toolchain_channel": channel,
        "source_commit": os.environ.get("GITHUB_SHA"),
        "pull_request_head": os.environ.get("Q06_HEAD_SHA"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "workflow_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "inputs_sha256": {path: digest((root / path).read_bytes()) for path in INPUT_PATHS},
        "host": {
            "os": os_name,
            "arch": arch,
            "python": platform.python_version(),
            "libc_reported": libc or None,
            "libc_version_reported": libc_version or None,
            "runner_image": os.environ.get("ImageOS"),  # noqa: SIM112 -- GitHub's actual casing
            "runner_image_version": os.environ.get("ImageVersion"),  # noqa: SIM112
        },
        "host_identity_matches": (os_name, arch) == (row["os"], row["arch"]),
        "commands": {},
        "build_and_no_device_smoke_passed": False,
        "matched_device_list_contract_passed": False,
        "static_musl_execution_observed": False,
        "full_native_runtime_qualified": False,
        "minimum_runtime_qualified": False,
        "application_lifecycle_qualified": False,
        "modern_mcp_qualified": False,
        "binary_reproducibility_established": False,
        "publication_authorized": False,
        "disposition": "held",
    }
    out.mkdir()
    if not receipt["host_identity_matches"]:
        receipt["receipt_state"] = "failed"
    save_receipt(out, receipt)
    if not receipt["host_identity_matches"]:
        raise ValueError("host OS or architecture does not match the native target")
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with pathlib.Path(output_path).open("a", encoding="utf-8") as stream:
            stream.write(f"toolchain={channel}\ntriple={row['triple']}\n")
    return receipt


def record_command(
    receipt: dict[str, Any],
    name: str,
    argv: list[str],
    cwd: pathlib.Path,
    out: pathlib.Path,
    env: dict[str, str],
    timeout: int,
) -> bool:
    command_env = os.environ.copy()
    command_env.update(env)
    command_env.pop("KVM_PASSWORD", None)
    log = out / f"{name}.log"
    started = time.monotonic()
    returncode = None
    error = None
    with log.open("wb") as stream:
        try:
            completed = subprocess.run(  # noqa: S603 -- fixed local build/fixture argv; no shell
                argv,
                cwd=cwd,
                env=command_env,
                stdout=stream,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                check=False,
            )
            returncode = completed.returncode
        except (OSError, subprocess.TimeoutExpired) as exc:
            error = type(exc).__name__
            stream.write(f"\n{error}: command did not complete\n".encode())
    data = log.read_bytes()
    passed = returncode == 0 and error is None
    # A timeout reaps the direct child, but its descendants may retain the
    # output handle. Keep that log without asserting a final byte identity.
    log_is_final = error != "TimeoutExpired"
    receipt["commands"][name] = {
        "argv": argv,
        "status": "passed" if passed else "failed",
        "returncode": returncode,
        "error": error,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "log": log.name,
        "log_identity": "final" if log_is_final else "provisional",
        "log_sha256": digest(data) if log_is_final else None,
    }
    save_receipt(out, receipt)
    print(f"{name}: {receipt['commands'][name]['status']}")
    if not passed:
        print("\n".join(data.decode("utf-8", errors="replace").splitlines()[-80:]))
    return passed


def build_environment(target: dict[str, str], cwd: pathlib.Path) -> dict[str, str]:
    triple = target["triple"]
    env = {"CARGO_TARGET_DIR": str(cwd / "target"), "CARGO_TERM_COLOR": "never", "LC_ALL": "C"}
    if target["libc"] == "musl":
        env[f"CARGO_TARGET_{triple.upper().replace('-', '_')}_LINKER"] = "musl-gcc"
        env[f"CC_{triple.replace('-', '_')}"] = "musl-gcc"
        env[f"CARGO_TARGET_{triple.upper().replace('-', '_')}_RUSTFLAGS"] = (
            "-C target-feature=+crt-static"
        )
    if target["os"] == "windows":
        env[f"CC_{triple.replace('-', '_')}"] = "clang-cl"
        env[f"CXX_{triple.replace('-', '_')}"] = "clang-cl"
        env[f"CARGO_TARGET_{triple.upper().replace('-', '_')}_RUSTFLAGS"] = "-C link-arg=/Brepro"
    return env


def run_native(root: pathlib.Path, out: pathlib.Path) -> bool:
    receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
    if receipt["receipt_state"] != "prepared":
        raise ValueError("use a fresh prepared directory for each native evidence attempt")
    receipt["receipt_state"] = "running"
    save_receipt(out, receipt)
    target = receipt["target"]
    triple = target["triple"]
    cwd = root / "ipkvm"
    env = build_environment(target, cwd)
    receipt["build_environment_overrides"] = env

    def run(name: str, argv: list[str], timeout: int = 60) -> None:
        if not record_command(receipt, name, argv, cwd, out, env, timeout):
            raise RuntimeError(f"{name} did not pass; original log retained")

    try:
        if not receipt["host_identity_matches"]:
            raise ValueError("native host identity was not established")
        for path, expected in receipt["inputs_sha256"].items():
            if digest((root / path).read_bytes()) != expected:
                raise ValueError("source inputs changed after preparation")
        run("rustc", ["rustc", "-vV"])
        run("cargo", ["cargo", "--version"])
        run("active_toolchain", ["rustup", "show", "active-toolchain"])
        compiler = (out / "rustc.log").read_text(encoding="utf-8")
        expected_host = triple.replace("-musl", "-gnu")
        if not re.search(rf"^host: {re.escape(expected_host)}$", compiler, re.MULTILINE):
            raise ValueError("Rust compiler host does not match the declared native architecture")
        if target["libc"] == "musl":
            run("musl_compiler", ["musl-gcc", "--version"])
            run("musl_packages", ["dpkg-query", "--show", "musl", "musl-dev", "musl-tools"])
        elif target["os"] != "windows":
            run("c_compiler", ["cc", "--version"])
        if target["os"] == "windows":
            run("c_compiler", ["clang-cl", "--version"])
            if target["arch"] == "x86_64":
                run("assembler", ["nasm", "-v"])
        run(
            "release_build",
            ["cargo", "build", "--locked", "--release", "--target", triple, "--bin", "ipkvm"],
            1800,
        )
        run(
            "stdio_contract",
            [
                "cargo",
                "test",
                "--locked",
                "--release",
                "--target",
                triple,
                "--test",
                "stdio_contract",
            ],
            900,
        )
        stdio_log = (out / "stdio_contract.log").read_text(encoding="utf-8", errors="replace")
        if not re.search(
            r"^test result: ok\. 3 passed; 0 failed; 0 ignored; "
            r"0 measured; 0 filtered out(?:;|$)",
            stdio_log,
            re.MULTILINE,
        ):
            raise ValueError("the complete stdio suite did not report three successful tests")
        receipt["commands"]["stdio_contract"]["validated_test_count"] = 3
        run(
            "device_list_contract",
            [
                "cargo",
                "test",
                "--locked",
                "--release",
                "--target",
                triple,
                "--test",
                "device_list_contract",
            ],
            300,
        )
        list_log = (out / "device_list_contract.log").read_text(encoding="utf-8", errors="replace")
        if not re.search(
            r"^test result: ok\. 5 passed; 0 failed; 0 ignored; "
            r"0 measured; 0 filtered out(?:;|$)",
            list_log,
            re.MULTILINE,
        ):
            raise ValueError("the complete device-list suite did not report five successful tests")
        receipt["commands"]["device_list_contract"]["validated_test_count"] = 5
        executable = "ipkvm.exe" if target["os"] == "windows" else "ipkvm"
        built = cwd / "target" / triple / "release" / executable
        data = built.read_bytes()
        identity = inspect_binary(data, target["os"], target["arch"])
        receipt["binary"] = {
            "name": executable,
            "sha256": digest(data),
            "size": len(data),
            "identity": identity,
        }
        staged = out / executable
        shutil.copy2(built, staged)
        if target["libc"] == "musl" and not identity["static_linkage_observed"]:
            raise ValueError("musl executable has PT_INTERP or DT_NEEDED; static evidence held")
        run("cli_version", [str(staged), "--version"])
        run("cli_help", [str(staged), "--help"])
        version = tomllib.loads((cwd / "Cargo.toml").read_text(encoding="utf-8"))["package"][
            "version"
        ]
        if (out / "cli_version.log").read_text(encoding="utf-8").strip() != f"ipkvm {version}":
            raise ValueError("CLI version did not match the manifest")
        if "Usage:" not in (out / "cli_help.log").read_text(encoding="utf-8"):
            raise ValueError("CLI help did not contain usage information")
        if digest(staged.read_bytes()) != receipt["binary"]["sha256"]:
            raise ValueError("executed binary bytes changed")
        if (
            digest((cwd / "Cargo.lock").read_bytes())
            != receipt["inputs_sha256"]["ipkvm/Cargo.lock"]
        ):
            raise ValueError("the dependency lock changed during the build")
        receipt["build_and_no_device_smoke_passed"] = True
        receipt["matched_device_list_contract_passed"] = True
        receipt["static_musl_execution_observed"] = target["libc"] == "musl"
        receipt["receipt_state"] = "observed"
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        receipt["receipt_state"] = "failed"
        receipt["failure"] = str(exc)
        print(f"Native evidence held: {exc}")
    save_receipt(out, receipt)
    return receipt["build_and_no_device_smoke_passed"]


def finalize(out: pathlib.Path) -> None:
    receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
    steps = json.loads(os.environ.get("Q06_STEP_OUTCOMES", "{}"))
    receipt["workflow_steps"] = {name: step.get("outcome") for name, step in steps.items()}
    if receipt["workflow_steps"].get("native") != "success":
        receipt["receipt_state"] = "failed"
        receipt["build_and_no_device_smoke_passed"] = False
        receipt["matched_device_list_contract_passed"] = False
        receipt["static_musl_execution_observed"] = False
    save_receipt(out, receipt)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "run", "finalize"))
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path.cwd())
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--target", choices=sorted(PRIMARY_IDS))
    parser.add_argument("--runner")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if args.phase == "prepare":
        if not args.target or not args.runner:
            parser.error("prepare requires --target and --runner")
        prepare(root, args.target, args.runner, out)
    elif args.phase == "run":
        if not run_native(root, out):
            raise SystemExit(1)
    else:
        finalize(out)


if __name__ == "__main__":
    main()
