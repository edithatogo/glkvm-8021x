"""JSON-schema contract, golden snapshot and negative-path tests for tool outputs."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import tempfile
import unittest

from bench import contracts, report, run_bench

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = pathlib.Path(__file__).with_name("testdata") / "layered_mock.md"

_spec = importlib.util.spec_from_file_location("agent_kvmd", ROOT / "agent-plane" / "agent-kvmd.py")
assert _spec
assert _spec.loader
agent = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(agent)


class TestSchemaValidator(unittest.TestCase):
    def test_validator_reports_each_violation_kind(self) -> None:
        schema = {
            "type": "object",
            "required": ["a"],
            "additionalProperties": False,
            "properties": {
                "a": {"type": "integer", "minimum": 1, "maximum": 3},
                "b": {"enum": ["x"]},
                "c": {"type": "string", "pattern": "[a-z]+"},
                "d": {"type": "array", "items": {"type": "boolean"}},
                "e": {"const": 1},
            },
        }
        self.assertEqual(
            contracts.validate({"a": 2, "b": "x", "c": "ok", "d": [True], "e": 1}, schema), []
        )
        bad = contracts.validate(
            {"a": True, "b": "y", "c": "NO", "d": [1], "e": 2, "z": 0},
            schema,
        )
        joined = "\n".join(bad)
        for needle in (
            "expected ['integer']",
            "not in",
            "does not match",
            "[0]",
            "const",
            "unexpected",
        ):
            self.assertIn(needle, joined)
        self.assertIn("required property missing", "\n".join(contracts.validate({}, schema)))
        self.assertTrue(contracts.validate(5, {"minimum": 6}))
        self.assertTrue(contracts.validate(9, {"maximum": 6}))


class TestOutputContracts(unittest.TestCase):
    def test_mock_report_json_matches_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "r"
            rc = run_bench.main(["--tier", "all", "--device", "mock", "--mock", "--out", str(out)])
            self.assertEqual(rc, 0)
            data = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(contracts.validate(data, contracts.REPORT_SCHEMA), [])

    def test_live_report_never_leaks_mock_into_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "r"
            run_bench.main(["--tier", "layered", "--device", "x", "--out", str(out)])
            data = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(contracts.validate(data, contracts.REPORT_SCHEMA), [])
        self.assertEqual(data["source"], "hardware")
        self.assertTrue(all(layer["source"] == "hardware" for layer in data["layered"]["layers"]))

    def test_agent_plane_structures_match_contract(self) -> None:
        ring = agent.FailureRingBuffer()
        ring.push({"action": "click", "ok": True, "token": "secret"})
        self.assertEqual(contracts.validate(ring.snapshot(), contracts.BUNDLE_SCHEMA), [])
        self.assertNotIn("secret", json.dumps(ring.snapshot()))
        receipt = agent.build_action_receipt(
            ok=True,
            pre_hash="a",
            post_hash="b",
            diff_pct=1.5,
            signal_state="unknown",
            capture_gen=1,
        )
        self.assertEqual(contracts.validate(receipt, contracts.RECEIPT_SCHEMA), [])
        with tempfile.TemporaryDirectory() as td:
            log = pathlib.Path(td) / "audit.jsonl"
            agent.append_chained_audit(log, {"ts_epoch_ms": 1, "action": "status", "ok": True})
            entry = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(contracts.validate(entry, contracts.AUDIT_ENTRY_SCHEMA), [])

    def test_contract_rejects_regressions(self) -> None:
        bad_receipt = {"ok": "yes", "signal_state": "bogus"}
        self.assertTrue(contracts.validate(bad_receipt, contracts.RECEIPT_SCHEMA))
        oversize = {"byte_size": 1, "max_bytes": 10**9, "count": 0, "events": []}
        self.assertTrue(contracts.validate(oversize, contracts.BUNDLE_SCHEMA))


class TestGoldenSnapshot(unittest.TestCase):
    def test_layered_mock_markdown_matches_golden(self) -> None:
        from bench import layers

        data = {
            "device_profile": "golden-kvm",
            "layered": layers.run_layered_profile(
                codec="av1", resolution="3840x2160", overlay="netbird", mock=True
            ),
        }
        rendered = report.render_markdown(data)
        self.assertTrue(GOLDEN.exists(), f"missing golden snapshot {GOLDEN}")
        self.assertEqual(rendered, GOLDEN.read_text(encoding="utf-8"))


class TestNegativePaths(unittest.TestCase):
    def test_audit_chain_detects_deleted_and_reordered_entries(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = pathlib.Path(td) / "a.jsonl"
            for name in ("one", "two", "three"):
                agent.append_chained_audit(log, {"action": name, "ok": True})
            lines = log.read_text(encoding="utf-8").splitlines()
            self.assertTrue(agent.verify_chained_audit(log))
            log.write_text("\n".join([lines[0], lines[2]]) + "\n", encoding="utf-8")
            self.assertFalse(agent.verify_chained_audit(log), "deleted entry must break chain")
            log.write_text("\n".join([lines[1], lines[0], lines[2]]) + "\n", encoding="utf-8")
            self.assertFalse(agent.verify_chained_audit(log), "reordered entries must break chain")

    def test_policy_gates_fail_closed(self) -> None:
        with self.assertRaises(PermissionError):
            agent.validate_magic_hotkey(["SysRq", "b"], False)
        with self.assertRaises(PermissionError):
            agent.check_capability_tier("observe", "destroy")
        with self.assertRaises(RuntimeError):
            agent.check_coordinate_gen(3, 4)
        with self.assertRaises(ValueError):
            agent.validate_bind_address("0.0.0.0:8765")


if __name__ == "__main__":
    unittest.main()
