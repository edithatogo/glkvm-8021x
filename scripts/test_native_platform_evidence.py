"""Offline functional tests for native build receipt handling."""

from __future__ import annotations

import hashlib
import io
import json
import os
import pathlib
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from native_platform_evidence import (
    INPUT_PATHS,
    finalize,
    inspect_binary,
    main,
    prepare,
    record_command,
    run_native,
    save_receipt,
)

TARGETS = (
    ("linux-x64-gnu", "x86_64-unknown-linux-gnu", "linux", "x86_64", "glibc", "ubuntu-26.04"),
    (
        "linux-arm64-gnu",
        "aarch64-unknown-linux-gnu",
        "linux",
        "aarch64",
        "glibc",
        "ubuntu-26.04-arm",
    ),
    ("linux-x64-musl", "x86_64-unknown-linux-musl", "linux", "x86_64", "musl", "ubuntu-26.04"),
    (
        "linux-arm64-musl",
        "aarch64-unknown-linux-musl",
        "linux",
        "aarch64",
        "musl",
        "ubuntu-26.04-arm",
    ),
    ("macos-x64", "x86_64-apple-darwin", "macos", "x86_64", "libSystem", "macos-15-intel"),
    ("macos-arm64", "aarch64-apple-darwin", "macos", "aarch64", "libSystem", "macos-15"),
    (
        "windows-x64-msvc",
        "x86_64-pc-windows-msvc",
        "windows",
        "x86_64",
        "msvc-runtime",
        "windows-2025",
    ),
    (
        "windows-arm64-msvc",
        "aarch64-pc-windows-msvc",
        "windows",
        "aarch64",
        "msvc-runtime",
        "windows-11-arm",
    ),
)

TARGET_ENV_OVERRIDES = {
    "linux-x64-musl": {
        "CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER": "musl-gcc",
        "CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_RUSTFLAGS": "-C target-feature=+crt-static",
        "CC_x86_64_unknown_linux_musl": "musl-gcc",
    },
    "linux-arm64-musl": {
        "CARGO_TARGET_AARCH64_UNKNOWN_LINUX_MUSL_LINKER": "musl-gcc",
        "CARGO_TARGET_AARCH64_UNKNOWN_LINUX_MUSL_RUSTFLAGS": "-C target-feature=+crt-static",
        "CC_aarch64_unknown_linux_musl": "musl-gcc",
    },
    "windows-x64-msvc": {
        "CARGO_TARGET_X86_64_PC_WINDOWS_MSVC_RUSTFLAGS": "-C link-arg=/Brepro",
        "CC_x86_64_pc_windows_msvc": "clang-cl",
        "CXX_x86_64_pc_windows_msvc": "clang-cl",
    },
    "windows-arm64-msvc": {
        "CARGO_TARGET_AARCH64_PC_WINDOWS_MSVC_RUSTFLAGS": "-C link-arg=/Brepro",
        "CC_aarch64_pc_windows_msvc": "clang-cl",
        "CXX_aarch64_pc_windows_msvc": "clang-cl",
    },
}


def fixture_tree(root: pathlib.Path) -> None:
    for name in INPUT_PATHS:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("offline fixture only\n", encoding="utf-8")
    rows = []
    for target_id, triple, os_name, arch, libc, runner in TARGETS:
        rows.append(
            {
                "target_id": target_id,
                "triple": triple,
                "os": os_name,
                "arch": arch,
                "libc": libc,
                "runner": {"label": runner},
                "scope": "host_cli_mcp",
                "tier": "primary",
                "moscow": "Must",
            }
        )
    (root / INPUT_PATHS[0]).write_text(json.dumps({"targets": rows}), encoding="utf-8")
    (root / "ipkvm/Cargo.toml").write_text('[package]\nversion = "1.1.0"\n', encoding="utf-8")
    (root / "ipkvm/rust-toolchain.toml").write_text(
        '[toolchain]\nchannel = "stable"\n', encoding="utf-8"
    )


def prepared_fixture(root: pathlib.Path, row: tuple[str, ...]) -> pathlib.Path:
    target_id, _, os_name, arch, _, runner = row
    out = root / "evidence"
    system = {"macos": "Darwin", "windows": "Windows", "linux": "Linux"}[os_name]
    with (
        patch("native_platform_evidence.platform.system", return_value=system),
        patch("native_platform_evidence.platform.machine", return_value=arch),
        patch.dict(os.environ, {}, clear=True),
    ):
        prepare(root, target_id, runner, out)
    return out


def elf_fixture(*, machine: int = 62, interpreter: bool = False, needed: bool = False) -> bytes:
    """Construct ordinary ELF64 metadata; these fixture bytes are never executed."""
    kinds = [1]
    if interpreter:
        kinds.append(3)
    if needed:
        kinds.append(2)
    offset = 64 + len(kinds) * 56
    dynamic = struct.pack("<qQqQ", 1, 1, 0, 0) if needed else b""
    identity = b"\x7fELF\x02\x01\x01" + bytes(9)
    header = struct.pack(
        "<16sHHIQQQIHHHHHH", identity, 3, machine, 1, 0, 64, 0, 0, 64, 56, len(kinds), 0, 0, 0
    )
    entries = b"".join(
        struct.pack(
            "<IIQQQQQQ",
            kind,
            4,
            offset if kind == 2 else 0,
            0,
            0,
            len(dynamic) if kind == 2 else 0,
            0,
            8,
        )
        for kind in kinds
    )
    return header + entries + dynamic


class BinaryIdentityTests(unittest.TestCase):
    def test_x64_static_elf(self) -> None:
        result = inspect_binary(elf_fixture(), "linux", "x86_64")
        self.assertEqual(result["format"], "ELF64")
        self.assertFalse(result["has_interpreter"])
        self.assertEqual(result["needed_entries"], 0)
        self.assertTrue(result["static_linkage_observed"])

    def test_arm64_static_elf(self) -> None:
        result = inspect_binary(elf_fixture(machine=183), "linux", "aarch64")
        self.assertTrue(result["static_linkage_observed"])

    def test_interpreter_prevents_static_claim(self) -> None:
        result = inspect_binary(elf_fixture(interpreter=True), "linux", "x86_64")
        self.assertTrue(result["has_interpreter"])
        self.assertFalse(result["static_linkage_observed"])

    def test_needed_library_prevents_static_claim(self) -> None:
        result = inspect_binary(elf_fixture(needed=True), "linux", "x86_64")
        self.assertEqual(result["needed_entries"], 1)
        self.assertFalse(result["static_linkage_observed"])

    def test_wrong_machine_is_not_native_evidence(self) -> None:
        with self.assertRaises(ValueError):
            inspect_binary(elf_fixture(machine=183), "linux", "x86_64")

    def test_incomplete_metadata_is_not_static_evidence(self) -> None:
        for data in (b"", elf_fixture()[:70], elf_fixture(needed=True)[:-8]):
            with self.subTest(size=len(data)), self.assertRaises(ValueError):
                inspect_binary(data, "linux", "x86_64")

    def test_windows_machine_identity(self) -> None:
        for machine, arch in ((0x8664, "x86_64"), (0xAA64, "aarch64")):
            data = bytearray(128)
            data[:2] = b"MZ"
            struct.pack_into("<I", data, 60, 64)
            data[64:68] = b"PE\0\0"
            struct.pack_into("<H", data, 68, machine)
            result = inspect_binary(bytes(data), "windows", arch)
            self.assertEqual(result["format"], "PE")
            self.assertEqual(result["arch"], arch)

    def test_macos_machine_identity(self) -> None:
        for machine, arch in ((0x01000007, "x86_64"), (0x0100000C, "aarch64")):
            data = struct.pack("<IIIIIIII", 0xFEEDFACF, machine, 0, 2, 0, 0, 0, 0)
            result = inspect_binary(data, "macos", arch)
            self.assertEqual(result["format"], "Mach-O64")
            self.assertEqual(result["arch"], arch)


class CommandReceiptTests(unittest.TestCase):
    def test_nonzero_exit_and_log_bytes_are_retained(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            out = pathlib.Path(temp)
            receipt = {"commands": {}, "publication_authorized": False, "disposition": "held"}
            passed = record_command(
                receipt,
                "fixture_failure",
                [sys.executable, "-c", "print('fixture'); exit(3)"],
                out,
                out,
                {},
                10,
            )
            save_receipt(out, receipt)
            stored = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            log = (out / "fixture_failure.log").read_bytes()
            self.assertFalse(passed)
            self.assertEqual(stored["commands"]["fixture_failure"]["returncode"], 3)
            self.assertEqual(
                stored["commands"]["fixture_failure"]["log_sha256"], hashlib.sha256(log).hexdigest()
            )
            self.assertEqual(stored["commands"]["fixture_failure"]["log_identity"], "final")
            self.assertIn(b"fixture", log)
            self.assertFalse(stored["publication_authorized"])
            self.assertEqual(stored["disposition"], "held")

    def test_successful_command_keeps_actual_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            out = pathlib.Path(temp)
            receipt = {"commands": {}}
            self.assertTrue(
                record_command(
                    receipt,
                    "fixture_success",
                    [sys.executable, "-c", "print('observed')"],
                    out,
                    out,
                    {},
                    10,
                )
            )
            self.assertEqual(receipt["commands"]["fixture_success"]["returncode"], 0)
            log = (out / "fixture_success.log").read_bytes()
            self.assertIn(b"observed", log)
            self.assertEqual(receipt["commands"]["fixture_success"]["log_identity"], "final")
            self.assertEqual(
                receipt["commands"]["fixture_success"]["log_sha256"],
                hashlib.sha256(log).hexdigest(),
            )

    def test_missing_executable_is_recorded_as_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            out = pathlib.Path(temp)
            receipt = {"commands": {}}
            self.assertFalse(
                record_command(
                    receipt,
                    "missing_tool",
                    [str(out / "not-a-tool")],
                    out,
                    out,
                    {},
                    10,
                )
            )
            self.assertIsNone(receipt["commands"]["missing_tool"]["returncode"])
            self.assertEqual(receipt["commands"]["missing_tool"]["status"], "failed")

    def test_timeout_retains_an_unsuccessful_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            out = pathlib.Path(temp)
            receipt = {"commands": {}}
            with patch(
                "native_platform_evidence.subprocess.run",
                side_effect=subprocess.TimeoutExpired("fixture", 1),
            ):
                self.assertFalse(record_command(receipt, "timeout", ["fixture"], out, out, {}, 1))
            self.assertEqual(receipt["commands"]["timeout"]["error"], "TimeoutExpired")
            self.assertEqual(receipt["commands"]["timeout"]["status"], "failed")
            self.assertEqual(receipt["commands"]["timeout"]["log_identity"], "provisional")
            self.assertIsNone(receipt["commands"]["timeout"]["log_sha256"])

    def test_timeout_log_identity_remains_provisional_after_child_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            out = pathlib.Path(temp)
            ready, release, done = (out / name for name in ("ready", "release", "done"))
            child = (
                "import os,pathlib,sys,time\n"
                "ready,release,done = map(pathlib.Path,sys.argv[1:])\n"
                "ready.write_text('ready',encoding='utf-8')\n"
                "deadline = time.monotonic() + 6\n"
                "while not release.exists() and time.monotonic() < deadline:\n"
                "    time.sleep(0.01)\n"
                "if release.exists():\n"
                "    print('late harmless child output',flush=True)\n"
                "for descriptor in (1,2):\n"
                "    try: os.close(descriptor)\n"
                "    except OSError: pass\n"
                "done.write_text('closed',encoding='utf-8')\n"
                "os._exit(0)\n"
            )
            parent = (
                "import subprocess,sys,time\n"
                f"subprocess.Popen([sys.executable,'-c',{child!r},*sys.argv[1:]])\n"
                "time.sleep(10)\n"
            )
            receipt = {"commands": {}, "publication_authorized": False, "disposition": "held"}
            try:
                passed = record_command(
                    receipt,
                    "timeout_child",
                    [sys.executable, "-c", parent, str(ready), str(release), str(done)],
                    out.parent,
                    out,
                    {},
                    2,
                )
                self.assertFalse(passed)
                self.assertTrue(ready.exists(), "the inert child must start before timeout")
                initial_log = (out / "timeout_child.log").read_bytes()
            finally:
                release.touch()
                deadline = time.monotonic() + 5
                while not done.exists() and time.monotonic() < deadline:
                    time.sleep(0.01)
            # The child closes inherited log handles before signaling completion,
            # so Windows cleanup does not depend on a process-shutdown race.
            self.assertTrue(done.exists(), "the inert child must close its log handles")
            final_log = (out / "timeout_child.log").read_bytes()
            self.assertNotEqual(initial_log, final_log)
            self.assertIn(b"late harmless child output", final_log)
            stored = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            command = stored["commands"]["timeout_child"]
            self.assertEqual(command["error"], "TimeoutExpired")
            self.assertEqual(command["status"], "failed")
            self.assertIsNone(command["log_sha256"])
            self.assertEqual(command["log_identity"], "provisional")
            self.assertFalse(stored["publication_authorized"])
            self.assertEqual(stored["disposition"], "held")


class NativeOrchestrationTests(unittest.TestCase):
    """Mocked tool responses validate orchestration, never claim an actual Rust build."""

    def fake_command(self, receipt, name, argv, cwd, out, env, timeout):
        target = receipt["target"]
        triple = target["triple"]
        text = "fixture output\n"
        if name == "rustc":
            text = f"rustc fixture\nhost: {triple.replace('-musl', '-gnu')}\n"
        elif name == "release_build":
            self.assertEqual(
                argv,
                ["cargo", "build", "--locked", "--release", "--target", triple, "--bin", "ipkvm"],
            )
            binary = (
                cwd
                / "target"
                / triple
                / "release"
                / ("ipkvm.exe" if target["os"] == "windows" else "ipkvm")
            )
            binary.parent.mkdir(parents=True)
            if target["os"] == "linux":
                data = elf_fixture(machine=62 if target["arch"] == "x86_64" else 183)
            elif target["os"] == "macos":
                data = struct.pack(
                    "<IIIIIIII",
                    0xFEEDFACF,
                    0x01000007 if target["arch"] == "x86_64" else 0x0100000C,
                    0,
                    2,
                    0,
                    0,
                    0,
                    0,
                )
            else:
                data = bytearray(128)
                data[:2] = b"MZ"
                struct.pack_into("<I", data, 60, 64)
                data[64:68] = b"PE\0\0"
                struct.pack_into("<H", data, 68, 0x8664 if target["arch"] == "x86_64" else 0xAA64)
            binary.write_bytes(data)
        elif name == "stdio_contract":
            self.assertIn("--locked", argv)
            self.assertEqual(
                argv,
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
            )
            text = "test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out\n"
        elif name == "device_list_contract":
            self.assertEqual(
                argv,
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
            )
            text = "test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out\n"
        elif name == "cli_version":
            text = "ipkvm 1.1.0\n"
        elif name == "cli_help":
            text = "Usage: ipkvm [OPTIONS] <COMMAND>\n"
        (out / f"{name}.log").write_text(text, encoding="utf-8")
        receipt["commands"][name] = {"status": "passed", "returncode": 0, "argv": argv}
        return True

    def test_all_native_targets_have_distinct_evidence_and_remain_held(self) -> None:
        for row in TARGETS:
            with self.subTest(target=row[0]), tempfile.TemporaryDirectory() as temp:
                root = pathlib.Path(temp)
                fixture_tree(root)
                out = prepared_fixture(root, row)
                with patch(
                    "native_platform_evidence.record_command", side_effect=self.fake_command
                ) as command:
                    self.assertTrue(run_native(root, out))
                receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
                expected_env = {
                    "CARGO_TARGET_DIR": str(root / "ipkvm/target"),
                    "CARGO_TERM_COLOR": "never",
                    "LC_ALL": "C",
                    **TARGET_ENV_OVERRIDES.get(row[0], {}),
                }
                self.assertEqual(receipt["build_environment_overrides"], expected_env)
                for invocation in command.call_args_list:
                    self.assertEqual(invocation.args[5], expected_env)
                self.assertEqual(receipt["target"]["triple"], row[1])
                self.assertEqual(receipt["binary"]["identity"]["arch"], row[3])
                self.assertEqual(receipt["static_musl_execution_observed"], row[4] == "musl")
                self.assertTrue(receipt["matched_device_list_contract_passed"])
                self.assertEqual(receipt["commands"]["stdio_contract"]["validated_test_count"], 3)
                self.assertIn("device_list_contract", receipt["commands"])
                self.assertFalse(receipt["publication_authorized"])
                self.assertFalse(receipt["minimum_runtime_qualified"])
                self.assertFalse(receipt["application_lifecycle_qualified"])
                self.assertFalse(receipt["full_native_runtime_qualified"])
                self.assertFalse(receipt["binary_reproducibility_established"])
                self.assertFalse(receipt["modern_mcp_qualified"])
                self.assertEqual(receipt["disposition"], "held")
                with self.assertRaises(ValueError):
                    run_native(root, out)

    def test_workflow_cli_binds_inputs_and_finalizes_a_successful_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            fixture_tree(root)
            out = root / "evidence"
            outputs = root / "github-output"
            args = [
                "native-evidence",
                "prepare",
                "--root",
                str(root),
                "--out",
                str(out),
                "--target",
                TARGETS[0][0],
                "--runner",
                TARGETS[0][5],
            ]
            environment = {
                "GITHUB_OUTPUT": str(outputs),
                "GITHUB_SHA": "f" * 40,
                "Q06_HEAD_SHA": "a" * 40,
            }
            with (
                patch("sys.argv", args),
                patch.dict(os.environ, environment, clear=True),
                patch("native_platform_evidence.platform.system", return_value="Linux"),
                patch("native_platform_evidence.platform.machine", return_value="x86_64"),
            ):
                main()
            self.assertEqual(
                outputs.read_text(encoding="utf-8"),
                "toolchain=stable\ntriple=x86_64-unknown-linux-gnu\n",
            )
            args = ["native-evidence", "run", "--root", str(root), "--out", str(out)]
            with (
                patch("sys.argv", args),
                patch("native_platform_evidence.record_command", side_effect=self.fake_command),
            ):
                main()
            args = ["native-evidence", "finalize", "--out", str(out)]
            with (
                patch("sys.argv", args),
                patch.dict(
                    os.environ,
                    {"Q06_STEP_OUTCOMES": json.dumps({"native": {"outcome": "success"}})},
                ),
            ):
                main()
            receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(receipt["receipt_state"], "observed")
            self.assertEqual(receipt["source_commit"], "f" * 40)
            self.assertEqual(receipt["pull_request_head"], "a" * 40)
            self.assertTrue(receipt["build_and_no_device_smoke_passed"])
            self.assertFalse(receipt["publication_authorized"])

    def test_preparation_rejects_incomplete_registry_runner_and_channel(self) -> None:
        for scenario in ("registry", "runner", "channel"):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as temp:
                root = pathlib.Path(temp)
                fixture_tree(root)
                runner = TARGETS[0][5]
                if scenario == "registry":
                    path = root / INPUT_PATHS[0]
                    value = json.loads(path.read_text(encoding="utf-8"))
                    value["targets"].pop()
                    path.write_text(json.dumps(value), encoding="utf-8")
                elif scenario == "runner":
                    runner = "different-runner"
                else:
                    (root / "ipkvm/rust-toolchain.toml").write_text(
                        '[toolchain]\nchannel = "stable/override"\n', encoding="utf-8"
                    )
                with self.assertRaises(ValueError):
                    prepare(root, TARGETS[0][0], runner, root / "evidence")

    def test_mismatched_host_retains_a_failed_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            fixture_tree(root)
            out = root / "evidence"
            with (
                patch("native_platform_evidence.platform.system", return_value="Linux"),
                patch("native_platform_evidence.platform.machine", return_value="aarch64"),
                self.assertRaises(ValueError),
            ):
                prepare(root, TARGETS[0][0], TARGETS[0][5], out)
            receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertFalse(receipt["host_identity_matches"])
            self.assertEqual(receipt["receipt_state"], "failed")
            self.assertFalse(receipt["build_and_no_device_smoke_passed"])

    def test_failed_build_stops_before_any_runtime_check(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            root = pathlib.Path(temp)
            fixture_tree(root)
            out = prepared_fixture(root, TARGETS[0])

            def failed_build(receipt, name, *args):
                if name == "release_build":
                    receipt["commands"][name] = {"status": "failed", "returncode": 2}
                    return False
                return self.fake_command(receipt, name, *args)

            with patch("native_platform_evidence.record_command", side_effect=failed_build):
                self.assertFalse(run_native(root, out))
            receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(receipt["receipt_state"], "failed")
            self.assertNotIn("stdio_contract", receipt["commands"])
            self.assertNotIn("device_list_contract", receipt["commands"])
            self.assertNotIn("cli_version", receipt["commands"])

    def test_incomplete_stdio_suite_cannot_pass(self) -> None:
        for counts in (
            "0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out",
            "1 passed; 0 failed; 0 ignored; 0 measured; 2 filtered out",
            "2 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out",
            "3 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out",
            "4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out",
        ):
            with (
                self.subTest(counts=counts),
                tempfile.TemporaryDirectory() as temp,
                redirect_stdout(io.StringIO()),
            ):
                root = pathlib.Path(temp)
                fixture_tree(root)
                out = prepared_fixture(root, TARGETS[0])

                def incomplete_suite(receipt, name, argv, cwd, evidence_out, *args, counts=counts):
                    result = self.fake_command(receipt, name, argv, cwd, evidence_out, *args)
                    if name == "stdio_contract":
                        (evidence_out / "stdio_contract.log").write_text(
                            f"test result: ok. {counts}\n", encoding="utf-8"
                        )
                    return result

                with patch("native_platform_evidence.record_command", side_effect=incomplete_suite):
                    self.assertFalse(run_native(root, out))
                receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
                self.assertEqual(receipt["receipt_state"], "failed")
                self.assertFalse(receipt["build_and_no_device_smoke_passed"])
                self.assertFalse(receipt["publication_authorized"])
                self.assertEqual(receipt["disposition"], "held")
                self.assertNotIn("device_list_contract", receipt["commands"])

    def test_incomplete_device_list_suite_cannot_pass(self) -> None:
        for counts in (
            "0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out",
            "4 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out",
            "4 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out",
            "5 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out",
            "6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out",
        ):
            with (
                self.subTest(counts=counts),
                tempfile.TemporaryDirectory() as temp,
                redirect_stdout(io.StringIO()),
            ):
                root = pathlib.Path(temp)
                fixture_tree(root)
                out = prepared_fixture(root, TARGETS[0])

                def incomplete_suite(receipt, name, argv, cwd, evidence_out, *args, counts=counts):
                    result = self.fake_command(receipt, name, argv, cwd, evidence_out, *args)
                    if name == "device_list_contract":
                        (evidence_out / "device_list_contract.log").write_text(
                            f"test result: ok. {counts}\n", encoding="utf-8"
                        )
                    return result

                with patch("native_platform_evidence.record_command", side_effect=incomplete_suite):
                    self.assertFalse(run_native(root, out))
                receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
                self.assertEqual(receipt["receipt_state"], "failed")
                self.assertFalse(receipt["matched_device_list_contract_passed"])
                self.assertFalse(receipt["build_and_no_device_smoke_passed"])
                self.assertFalse(receipt["publication_authorized"])
                self.assertEqual(receipt["disposition"], "held")
                self.assertNotIn("cli_version", receipt["commands"])

    def test_changed_source_inputs_stop_before_tool_execution(self) -> None:
        for name in (
            "ipkvm/Cargo.lock",
            "ipkvm/tests/device_list_contract.rs",
            "ipkvm/schemas/device-list-result-v1.json",
        ):
            with (
                self.subTest(path=name),
                tempfile.TemporaryDirectory() as temp,
                redirect_stdout(io.StringIO()),
            ):
                root = pathlib.Path(temp)
                fixture_tree(root)
                out = prepared_fixture(root, TARGETS[0])
                (root / name).write_text("changed\n", encoding="utf-8")
                with patch("native_platform_evidence.record_command") as command:
                    self.assertFalse(run_native(root, out))
                    command.assert_not_called()

    def test_partial_setup_receipt_remains_failed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            fixture_tree(root)
            out = prepared_fixture(root, TARGETS[0])
            steps = {"toolchain": {"outcome": "failure"}, "native": {"outcome": "skipped"}}
            with patch.dict(os.environ, {"Q06_STEP_OUTCOMES": json.dumps(steps)}):
                finalize(out)
            receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(receipt["receipt_state"], "failed")
            self.assertEqual(receipt["workflow_steps"]["toolchain"], "failure")
            self.assertFalse(receipt["build_and_no_device_smoke_passed"])
            self.assertFalse(receipt["matched_device_list_contract_passed"])

    def test_static_linkage_is_required_before_musl_execution_claim(self) -> None:
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            root = pathlib.Path(temp)
            fixture_tree(root)
            out = prepared_fixture(root, TARGETS[2])

            def dynamic_fixture(receipt, name, argv, cwd, *args):
                result = self.fake_command(receipt, name, argv, cwd, *args)
                if name == "release_build":
                    (cwd / "target" / TARGETS[2][1] / "release/ipkvm").write_bytes(
                        elf_fixture(needed=True)
                    )
                return result

            with patch("native_platform_evidence.record_command", side_effect=dynamic_fixture):
                self.assertFalse(run_native(root, out))
            receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertFalse(receipt["static_musl_execution_observed"])
            self.assertNotIn("cli_version", receipt["commands"])
