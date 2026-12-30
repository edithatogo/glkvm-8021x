"""Regression tests run the two official SDK probes against an inert executable."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).absolute().parent
SCHEMA = HERE.parents[3] / "ipkvm/schemas/device-list-result-v1.json"
NODE = shutil.which("node")
ALLOWED = {
    "initialize",
    "notifications/initialized",
    "ping",
    "tools/list",
    "tools/call",
    "notifications/cancelled",
}


class MaintainedClientMetadataTests(unittest.TestCase):
    def run_probe(self, language, scenario="valid", wrong_digest=False, optimized=False):
        with tempfile.TemporaryDirectory(prefix="q07-inert-") as directory:
            root = Path(directory)
            executable = root / "fixture"
            executable.write_text(
                f"#!{Path(sys.executable).absolute()}\n" + (HERE / "fixture_server.py").read_text()
            )
            executable.chmod(0o700)
            (root / "case.json").write_text(json.dumps({"scenario": scenario}))
            (root / "schema.json").write_bytes(SCHEMA.read_bytes())
            digest = hashlib.sha256(executable.read_bytes()).hexdigest()
            if wrong_digest:
                digest = "0" * 64
            if language == "python":
                cmd = [str(Path(sys.executable).absolute()), "-I"]
                if optimized:
                    cmd.append("-O")
                cmd.append(str(HERE / "probe_python.py"))
            else:
                self.assertIsNotNone(NODE, "The selected Node runtime is required")
                cmd = [NODE, str(HERE / "probe_typescript.mjs")]
            cmd += [str(executable), digest, str(SCHEMA)]
            env = {
                "HOME": str(root),
                "PATH": "/nonexistent",
                "LC_ALL": "C",
                "Q07_SYNTHETIC_PRIVATE_VALUE": "PRIVATE-FIXTURE-DETAIL",
            }
            # Only these fixed probe entrypoints and the generated inert executable can run.
            completed = subprocess.run(  # noqa: S603 -- fixed reviewed entrypoints; no shell
                cmd,
                env=env,
                cwd=root,
                capture_output=True,
                timeout=30,
                check=False,
            )
            events_file = root / "events.jsonl"
            events = (
                [json.loads(line) for line in events_file.read_text().splitlines()]
                if events_file.exists()
                else []
            )
            self.assertNotIn(b"PRIVATE-FIXTURE-DETAIL", completed.stdout + completed.stderr)
            self.assertFalse(
                any(
                    e["event"]
                    in {
                        "fixture_lifetime_expired",
                        "prohibited_fixture_call",
                        "unexpected_fixture_method",
                    }
                    for e in events
                )
            )
            for event in events:
                if event["event"] == "start":
                    self.assertTrue(event["empty_config"])
                    self.assertEqual(event["unexpected_environment_names"], [])
                if event["event"] == "request":
                    self.assertIn(event["method"], ALLOWED)
            # Observe only; never signal a PID recorded by the fixture.
            for event in events:
                if event["event"] != "start":
                    continue
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline:
                    try:
                        os.kill(event["pid"], 0)
                    except ProcessLookupError:
                        break
                    time.sleep(0.02)
                else:
                    self.fail("inert child still exists after the client returned")
            return completed, events

    def assert_rejected(self, result):
        completed, events = result
        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout, b"")
        self.assertTrue(
            completed.stderr.startswith(b"metadata probe failed:"), completed.stderr[:150]
        )
        return events

    def test_both_clients_execute_exact_empty_metadata_sequence(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                completed, events = self.run_probe(language)
                self.assertEqual(completed.returncode, 0, completed.stderr[:200])
                self.assertEqual(completed.stderr, b"")
                receipt = json.loads(completed.stdout)
                self.assertEqual(receipt["negotiated_protocol"], "2024-11-05")
                self.assertEqual(receipt["tool_count"], 14)
                self.assertTrue(receipt["cli_mcp_data_equal"])
                self.assertFalse(receipt["device_operations"])
                requests = [e for e in events if e["event"] == "request"]
                self.assertEqual(
                    [e["method"] for e in requests],
                    [
                        "initialize",
                        "notifications/initialized",
                        "ping",
                        "tools/list",
                        "tools/list",
                        "tools/call",
                    ],
                )
                self.assertEqual(
                    requests[-1]["params"], {"name": "kvm_list_devices", "arguments": {}}
                )
                self.assertEqual(sum(e["event"] == "start" for e in events), 2)

    def test_digest_mismatch_prevents_all_child_execution(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                events = self.assert_rejected(self.run_probe(language, wrong_digest=True))
                self.assertEqual(events, [])

    def test_python_optimization_is_rejected_before_child_execution(self):
        events = self.assert_rejected(self.run_probe("python", optimized=True))
        self.assertEqual(events, [])

    def test_inconsistent_cli_prevents_mcp_start(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                events = self.assert_rejected(self.run_probe(language, "bad_cli"))
                self.assertEqual([e["mode"] for e in events if e["event"] == "start"], ["list"])

    def test_second_catalogue_change_prevents_tool_call(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                events = self.assert_rejected(self.run_probe(language, "changed_catalogue"))
                methods = [e["method"] for e in events if e["event"] == "request"]
                self.assertEqual(methods.count("tools/list"), 2)
                self.assertNotIn("tools/call", methods)

    def test_pagination_rejected_without_fetching_another_page(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                events = self.assert_rejected(self.run_probe(language, "pagination"))
                methods = [e["method"] for e in events if e["event"] == "request"]
                self.assertEqual(methods.count("tools/list"), 1)
                self.assertNotIn("tools/call", methods)

    def test_invalid_advertised_schema_prevents_tool_call(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                events = self.assert_rejected(self.run_probe(language, "invalid_schema"))
                self.assertNotIn(
                    "tools/call", [e["method"] for e in events if e["event"] == "request"]
                )

    def test_invalid_result_is_redacted_and_rejected(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                self.assert_rejected(self.run_probe(language, "bad_result"))

    def test_silent_ping_times_out_and_inert_child_is_gone(self):
        for language in ["python", "typescript"]:
            with self.subTest(language=language):
                self.assert_rejected(self.run_probe(language, "timeout"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
