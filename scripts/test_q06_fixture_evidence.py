"""Tests for the non-executable Q06 packaging fixture."""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import runpy
import sys
import tarfile
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from q06_fixture_evidence import primary_targets, stage_fixture


def fixture_registry() -> dict:
    rows = [
        ("linux-x64-gnu", "x86_64-unknown-linux-gnu", "linux", "x86_64", "ubuntu-26.04"),
        ("linux-arm64-gnu", "aarch64-unknown-linux-gnu", "linux", "aarch64", "ubuntu-26.04-arm"),
        ("linux-x64-musl", "x86_64-unknown-linux-musl", "linux", "x86_64", "ubuntu-26.04"),
        ("linux-arm64-musl", "aarch64-unknown-linux-musl", "linux", "aarch64", "ubuntu-26.04-arm"),
        ("macos-x64", "x86_64-apple-darwin", "macos", "x86_64", "macos-15-intel"),
        ("macos-arm64", "aarch64-apple-darwin", "macos", "aarch64", "macos-15"),
        ("windows-x64-msvc", "x86_64-pc-windows-msvc", "windows", "x86_64", "windows-2025"),
        ("windows-arm64-msvc", "aarch64-pc-windows-msvc", "windows", "aarch64", "windows-11-arm"),
    ]
    return {
        "targets": [
            {
                "target_id": ident,
                "triple": triple,
                "os": system,
                "arch": arch,
                "runner": {"label": runner},
                "scope": "host_cli_mcp",
                "moscow": "Must",
                "tier": "primary",
            }
            for ident, triple, system, arch, runner in rows
        ]
    }


class TestQ06FixtureEvidence(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.registry = self.root / "registry.json"
        self.registry.write_text(json.dumps(fixture_registry()), encoding="utf-8")
        self.workflow_environment = {
            "GITHUB_SHA": "a" * 40,
            "GITHUB_RUN_ID": "123",
            "GITHUB_RUN_ATTEMPT": "2",
            "ImageOS": "fixture-image",
            "ImageVersion": "fixture-version",
        }

    def run_cli(self, target: str, runner: str, out: pathlib.Path) -> None:
        script = pathlib.Path(__file__).with_name("q06_fixture_evidence.py")
        arguments = [
            str(script),
            "--registry",
            str(self.registry),
            "--target",
            target,
            "--runner",
            runner,
            "--out",
            str(out),
        ]
        with (
            patch.dict(os.environ, self.workflow_environment, clear=True),
            patch.object(sys, "argv", arguments),
        ):
            runpy.run_path(str(script), run_name="__main__")

    def test_all_eight_rows_including_both_musl(self) -> None:
        records = primary_targets(fixture_registry())
        self.assertEqual(len(records), 8)
        self.assertIn("linux-x64-musl", records)
        self.assertIn("linux-arm64-musl", records)

    def test_missing_target_rejected(self) -> None:
        data = fixture_registry()
        data["targets"].pop()
        with self.assertRaises(ValueError):
            primary_targets(data)

    def test_duplicate_target_rejected(self) -> None:
        data = fixture_registry()
        data["targets"].append(data["targets"][0])
        with self.assertRaises(ValueError):
            primary_targets(data)

    def test_fixture_digest_binds_actual_bytes_and_is_held(self) -> None:
        out = self.root / "out"
        record = stage_fixture(self.registry, "linux-x64-musl", out)
        archive = out / record["archive"]["name"]
        self.assertEqual(
            record["archive"]["sha256"], hashlib.sha256(archive.read_bytes()).hexdigest()
        )
        self.assertTrue(record["inert_payload_verified"])
        self.assertFalse(record["native_runtime_qualified"])
        self.assertFalse(record["musl_runtime_qualified"])
        self.assertFalse(record["publication_authorized"])
        self.assertEqual(record["disposition"], "held")

    def test_windows_uses_zip_without_an_executable(self) -> None:
        out = self.root / "out"
        record = stage_fixture(self.registry, "windows-arm64-msvc", out)
        self.assertTrue(record["archive"]["name"].endswith(".zip"))
        self.assertEqual(record["member"], "fixture.txt")
        self.assertFalse(record["native_runtime_qualified"])

    def test_no_overwrite_of_existing_evidence(self) -> None:
        out = self.root / "out"
        out.mkdir()
        with self.assertRaises(FileExistsError):
            stage_fixture(self.registry, "macos-arm64", out)

    def test_cli_records_normalized_host_and_exact_inert_archive_bytes(self) -> None:
        cases = [
            (
                "linux-x64-musl",
                "ubuntu-26.04",
                "Linux",
                "x86_64",
                ("glibc", "2.42"),
                "linux",
                "x86_64",
            ),
            (
                "macos-arm64",
                "macos-15",
                "Darwin",
                "arm64",
                ("", ""),
                "macos",
                "aarch64",
            ),
            (
                "windows-x64-msvc",
                "windows-2025",
                "Windows",
                "AMD64",
                ("", ""),
                "windows",
                "x86_64",
            ),
        ]
        for target, runner, system, machine, libc, expected_os, expected_arch in cases:
            out = self.root / target
            with (
                self.subTest(target=target),
                patch("platform.system", return_value=system),
                patch("platform.machine", return_value=machine),
                patch("platform.libc_ver", return_value=libc),
                patch("platform.python_version", return_value="3.13.5"),
            ):
                self.run_cli(target, runner, out)
                record = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
                self.assertEqual(record["target_id"], target)
                self.assertEqual(record["expected_runner"], runner)
                self.assertEqual(record["host"]["os"], expected_os)
                self.assertEqual(record["host"]["arch"], expected_arch)
                self.assertEqual(record["host"]["python"], "3.13.5")
                self.assertEqual(record["host"]["libc_reported"], libc[0] or None)
                self.assertEqual(record["host"]["libc_version_reported"], libc[1] or None)
                self.assertEqual(record["host"]["runner_image"], "fixture-image")
                self.assertEqual(record["host"]["runner_image_version"], "fixture-version")
                self.assertTrue(record["host_identity_matches"])
                self.assertEqual(record["source_commit"], "a" * 40)
                self.assertEqual(record["workflow_run_id"], "123")
                self.assertEqual(record["workflow_run_attempt"], "2")
                self.assertEqual(
                    record["registry_sha256"],
                    hashlib.sha256(self.registry.read_bytes()).hexdigest(),
                )
                archive_path = out / record["archive"]["name"]
                archive_bytes = archive_path.read_bytes()
                self.assertEqual(record["archive"]["size"], len(archive_bytes))
                self.assertEqual(
                    record["archive"]["sha256"], hashlib.sha256(archive_bytes).hexdigest()
                )
                if expected_os == "windows":
                    with zipfile.ZipFile(archive_path) as archive:
                        self.assertEqual(archive.namelist(), ["fixture.txt"])
                        payload = archive.read("fixture.txt")
                else:
                    with tarfile.open(archive_path, "r:gz") as archive:
                        self.assertEqual(archive.getnames(), ["fixture.txt"])
                        self.assertEqual(archive.getmember("fixture.txt").mode, 0o644)
                        stream = archive.extractfile("fixture.txt")
                        if stream is None:
                            self.fail("fixture archive has no readable text member")
                        with stream:
                            payload = stream.read()
                self.assertEqual(payload, b"Q06 inert packaging evidence; not executable.\n")
                self.assertEqual(record["member_sha256"], hashlib.sha256(payload).hexdigest())
                self.assertEqual(record["evidence_class"], "inert_archive_fixture_only")
                self.assertEqual(record["disposition"], "held")
                for claim in (
                    "native_runtime_qualified",
                    "musl_runtime_qualified",
                    "application_lifecycle_qualified",
                    "publication_authorized",
                ):
                    self.assertFalse(record[claim])

    def test_cli_retains_held_receipt_when_runner_or_host_does_not_match(self) -> None:
        cases = [
            ("runner", "other-runner", "Linux", "x86_64", True),
            ("host", "ubuntu-26.04", "Windows", "AMD64", False),
        ]
        for name, runner, system, machine, host_matches in cases:
            out = self.root / name
            with (
                self.subTest(case=name),
                patch("platform.system", return_value=system),
                patch("platform.machine", return_value=machine),
                self.assertRaisesRegex(SystemExit, "fixture host or runner mismatch"),
            ):
                self.run_cli("linux-x64-gnu", runner, out)
            record = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(record["expected_runner"], "ubuntu-26.04")
            self.assertEqual(record["host_identity_matches"], host_matches)
            self.assertFalse(record["publication_authorized"])
            self.assertFalse(record["native_runtime_qualified"])
            self.assertEqual(record["disposition"], "held")
            self.assertTrue((out / record["archive"]["name"]).is_file())

    def test_registry_ignores_rows_outside_primary_must_host_scope(self) -> None:
        registry = fixture_registry()
        primary = registry["targets"][0]
        registry["targets"].extend(
            [
                {**primary, "scope": "agent_plane"},
                {**primary, "tier": "experimental"},
                {**primary, "moscow": "Should"},
            ]
        )
        self.assertEqual(primary_targets(registry), primary_targets(fixture_registry()))


if __name__ == "__main__":
    unittest.main()
