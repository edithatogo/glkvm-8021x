import hashlib
import io
import json
import os
import pathlib
import runpy
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from native_release_evidence import CONTEXT_ENV, aggregate, build_receipt, read_json, write_json


class TestNativeReleaseEvidence(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.context = {
            "repository": "fixture/example",
            "commit": "a" * 40,
            "tag": "v1.2.3",
            "workflow_ref": "fixture/example/.github/workflows/release.yml@refs/tags/v1.2.3",
            "workflow_sha": "a" * 40,
            "run_id": "100",
            "run_attempt": "1",
        }
        self.target = "x86_64-unknown-linux-gnu"
        self.other = "aarch64-apple-darwin"
        self.registry = self.root / "platforms.json"
        self.registry.write_text(
            json.dumps(
                {
                    "targets": [
                        {"triple": t, "scope": "host_cli_mcp", "tier": "primary", "moscow": "Must"}
                        for t in [self.target, self.other]
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.incoming = self.root / "incoming"
        self.incoming.mkdir()

    def archive(
        self, path: pathlib.Path, member: str = "ipkvm", data: bytes = b"inert fixture bytes"
    ) -> None:
        with tarfile.open(path, "w:gz") as tar:
            info = tarfile.TarInfo(member)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))

    def stage_files(
        self, target: str, folder: str | None = None, member: str = "ipkvm"
    ) -> pathlib.Path:
        directory = self.incoming / (folder or target)
        directory.mkdir()
        self.archive(directory / f"ipkvm-v1.2.3-{target}.tar.gz", member)
        (directory / f"ipkvm-v1.2.3-{target}.source-lock.cdx.json").write_text(
            '{"bomFormat":"CycloneDX","components":[]}', encoding="utf-8"
        )
        return directory

    def stage(self, target: str, folder: str | None = None) -> pathlib.Path:
        directory = self.stage_files(target, folder)
        write_json(directory / "target.json", build_receipt(directory, target, self.context))
        return directory

    def run_cli(self, *arguments: str) -> None:
        script = pathlib.Path(__file__).with_name("native_release_evidence.py")
        environment = {name: self.context[key] for key, name in CONTEXT_ENV.items()}
        with (
            patch.dict(os.environ, environment, clear=True),
            patch.object(sys, "argv", [str(script), *arguments]),
        ):
            runpy.run_path(str(script), run_name="__main__")

    def test_complete_inventory_is_deterministic_but_held(self) -> None:
        self.stage(self.other)
        first = self.stage(self.target)
        receipt = json.loads((first / "target.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["member"]["name"], "ipkvm")
        self.assertEqual(receipt["member"]["size_bytes"], 19)
        self.assertEqual(
            receipt["member"]["sha256"], hashlib.sha256(b"inert fixture bytes").hexdigest()
        )
        self.assertEqual(receipt["provenance_status"], "unverified")
        result = aggregate(self.incoming, self.registry, self.context)
        self.assertEqual(result, aggregate(self.incoming, self.registry, self.context))
        self.assertEqual(result["missing_targets"], [])
        self.assertEqual(result["publication"], {"authorized": False, "status": "held"})
        self.assertEqual(len(result["targets"]), 2)

    def test_missing_required_target_is_explicit(self) -> None:
        self.stage(self.target)
        result = aggregate(self.incoming, self.registry, self.context)
        self.assertEqual(result["missing_targets"], [self.other])
        self.assertFalse(result["publication"]["authorized"])

    def test_changed_archive_rejected(self) -> None:
        directory = self.stage(self.target)
        path = directory / f"ipkvm-v1.2.3-{self.target}.tar.gz"
        with path.open("ab") as stream:
            stream.write(b"different bytes")
        with self.assertRaises(ValueError):
            aggregate(self.incoming, self.registry, self.context)

    def test_wrong_member_rejected(self) -> None:
        directory = self.stage(self.target)
        self.archive(directory / f"ipkvm-v1.2.3-{self.target}.tar.gz", "other")
        with self.assertRaises(ValueError):
            build_receipt(directory, self.target, self.context)

    def test_context_mismatch_rejected(self) -> None:
        self.stage(self.target)
        changed = {**self.context, "run_attempt": "2"}
        with self.assertRaises(ValueError):
            aggregate(self.incoming, self.registry, changed)

    def test_duplicate_target_rejected(self) -> None:
        self.stage(self.target)
        self.stage(self.target, folder="copy")
        with self.assertRaises(ValueError):
            aggregate(self.incoming, self.registry, self.context)

    def test_extra_files_rejected(self) -> None:
        directory = self.stage(self.target)
        (directory / "extra.txt").write_text("unexpected", encoding="utf-8")
        with self.assertRaises(ValueError):
            aggregate(self.incoming, self.registry, self.context)

    def test_builder_cannot_be_substituted(self) -> None:
        directory = self.stage(self.target)
        changed = {**self.context, "workflow_ref": "fixture/example/.github/workflows/other.yml"}
        with self.assertRaises(ValueError):
            build_receipt(directory, self.target, changed)

    def test_cli_preserves_archive_source_and_publication_boundaries(self) -> None:
        directory = self.stage_files(self.target)
        self.run_cli("target", "--directory", str(directory), "--target", self.target)
        receipt = read_json(directory / "target.json")
        archive = directory / f"ipkvm-v1.2.3-{self.target}.tar.gz"
        source = directory / f"ipkvm-v1.2.3-{self.target}.source-lock.cdx.json"
        self.assertEqual(
            receipt["archive"]["sha256"], hashlib.sha256(archive.read_bytes()).hexdigest()
        )
        self.assertEqual(
            receipt["source_lock_inventory"]["sha256"],
            hashlib.sha256(source.read_bytes()).hexdigest(),
        )
        self.assertEqual(receipt["context"], self.context)
        self.assertEqual(receipt["built_package_inventory"], "pending")
        self.assertEqual(receipt["provenance_status"], "unverified")

        output = self.root / "release-candidate.json"
        self.run_cli(
            "aggregate",
            "--incoming",
            str(self.incoming),
            "--registry",
            str(self.registry),
            "--out",
            str(output),
        )
        result = read_json(output)
        self.assertEqual(result["missing_targets"], [self.other])
        self.assertEqual(result["publication"], {"authorized": False, "status": "held"})
        self.assertEqual(result["targets"][0]["member"], receipt["member"])
        self.assertEqual(
            result["targets"][0]["receipt"]["sha256"],
            hashlib.sha256((directory / "target.json").read_bytes()).hexdigest(),
        )

    def test_cli_does_not_replace_existing_receipt(self) -> None:
        directory = self.stage_files(self.target)
        arguments = ("target", "--directory", str(directory), "--target", self.target)
        self.run_cli(*arguments)
        path = directory / "target.json"
        original = path.read_bytes()
        with self.assertRaises(FileExistsError):
            self.run_cli(*arguments)
        self.assertEqual(path.read_bytes(), original)

    def test_only_primary_must_hosts_define_release_completeness(self) -> None:
        registry = read_json(self.registry)
        registry["targets"].extend(
            [
                {
                    "triple": "riscv64gc-unknown-linux-gnu",
                    "scope": "host_cli_mcp",
                    "tier": "experimental",
                    "moscow": "Must",
                },
                {
                    "triple": "x86_64-unknown-linux-musl",
                    "scope": "host_cli_mcp",
                    "tier": "primary",
                    "moscow": "Should",
                },
                {
                    "triple": "x86_64-pc-windows-msvc",
                    "scope": "agent_plane",
                    "tier": "primary",
                    "moscow": "Must",
                },
            ]
        )
        self.registry.write_text(json.dumps(registry), encoding="utf-8")
        result = aggregate(self.incoming, self.registry, self.context)
        self.assertEqual(result["required_targets"], sorted([self.target, self.other]))
        self.assertEqual(result["missing_targets"], sorted([self.target, self.other]))
        self.assertEqual(result["targets"], [])
        self.assertFalse(result["publication"]["authorized"])

    def test_empty_or_duplicate_required_targets_are_invalid(self) -> None:
        row = read_json(self.registry)["targets"][0]
        for rows in ([], [row, row]):
            with self.subTest(targets=rows):
                self.registry.write_text(json.dumps({"targets": rows}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    aggregate(self.incoming, self.registry, self.context)

    def test_json_receipts_require_unambiguous_finite_objects(self) -> None:
        path = self.root / "receipt.json"
        for content in ("[]", '{"version":1,"version":2}', '{"version":NaN}'):
            with self.subTest(content=content):
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_json(path)

    def test_invalid_workflow_identity_is_rejected_before_receipt_creation(self) -> None:
        directory = self.stage_files(self.target)
        incomplete = dict(self.context)
        incomplete.pop("run_attempt")
        invalid = [
            incomplete,
            {**self.context, "repository": "fixture"},
            {**self.context, "tag": "1.2.3"},
            {**self.context, "commit": "0" * 40},
            {**self.context, "workflow_sha": "b" * 40},
            {**self.context, "run_id": "0"},
            {**self.context, "run_attempt": "01"},
        ]
        for context in invalid:
            with self.subTest(context=context), self.assertRaises(ValueError):
                build_receipt(directory, self.target, context)
        self.assertFalse((directory / "target.json").exists())

    def test_source_lock_inventory_must_identify_its_format(self) -> None:
        directory = self.stage_files(self.target)
        source = directory / f"ipkvm-v1.2.3-{self.target}.source-lock.cdx.json"
        source.write_text('{"bomFormat":"other"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            build_receipt(directory, self.target, self.context)

    def test_windows_receipt_records_exe_member(self) -> None:
        target = "x86_64-pc-windows-msvc"
        directory = self.stage_files(target, member="ipkvm.exe")
        receipt = build_receipt(directory, target, self.context)
        self.assertEqual(receipt["target"], target)
        self.assertEqual(receipt["member"]["name"], "ipkvm.exe")
        self.assertEqual(
            receipt["member"]["sha256"], hashlib.sha256(b"inert fixture bytes").hexdigest()
        )
        self.assertEqual(receipt["built_package_inventory"], "pending")

    def test_member_inventory_hashes_all_chunks(self) -> None:
        directory = self.stage_files(self.target)
        data = b"inert fixture bytes" * 10000
        self.archive(directory / f"ipkvm-v1.2.3-{self.target}.tar.gz", data=data)
        receipt = build_receipt(directory, self.target, self.context)
        self.assertEqual(receipt["member"]["size_bytes"], len(data))
        self.assertEqual(receipt["member"]["sha256"], hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    unittest.main()
