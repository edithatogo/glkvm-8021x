"""Tests for the non-executable Q06 packaging fixture."""

from __future__ import annotations

import hashlib
import json
import pathlib
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
