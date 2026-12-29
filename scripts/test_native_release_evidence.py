import hashlib
import io
import json
import pathlib
import tarfile
import tempfile
import unittest

from native_release_evidence import aggregate, build_receipt, write_json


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

    def archive(self, path: pathlib.Path, member: str = "ipkvm") -> None:
        with tarfile.open(path, "w:gz") as tar:
            data = b"inert fixture bytes"
            info = tarfile.TarInfo(member)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))

    def stage(self, target: str, folder: str | None = None) -> pathlib.Path:
        directory = self.incoming / (folder or target)
        directory.mkdir()
        self.archive(directory / f"ipkvm-v1.2.3-{target}.tar.gz")
        (directory / f"ipkvm-v1.2.3-{target}.source-lock.cdx.json").write_text(
            '{"bomFormat":"CycloneDX","components":[]}', encoding="utf-8"
        )
        write_json(directory / "target.json", build_receipt(directory, target, self.context))
        return directory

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


if __name__ == "__main__":
    unittest.main()
