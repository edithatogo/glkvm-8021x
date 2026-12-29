"""Inert declared observations; no fixture is an actual device or witness receipt."""

from __future__ import annotations

import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from bench.recovery_evidence import assess_physical_recovery, main

SCENARIOS = (
    "ordinary_human_access",
    "lease_expiry",
    "restart",
    "installation",
    "upgrade",
    "rollback",
    "removal",
    "approved_recovery",
)


def declared_observations() -> dict:
    """Return fabricated metadata solely for offline validation tests."""
    return {
        "schema_version": 2,
        "record_type": "q04_physical_recovery_observation",
        "evidence_class": "physical",
        "state": "observed",
        "historical_failure_ref": {
            "source_commit": "2f240f0a5632e7ff84ad66d0aae8486571e841dd",
            "path": "bench/baselines/rm1v2-tier-a.json",
            "git_blob": "afb24c3c1bed93ffc5f1f5b7438ffef87f92e7eb",
        },
        "scope": {
            "model": "fixture-only-model",
            "firmware_version": "fixture-only-version",
            "firmware_digest": "a" * 64,
            "firmware_digest_unavailable_reason": None,
            "tested_source_commit": "b" * 40,
            "tested_artifact_digest": "c" * 64,
            "approved_lab_window": "fixture-only-approved-window",
            "independent_human_access_confirmed": True,
            "expected_services": ["fixture-ui", "fixture-media"],
        },
        "current_condition": {
            "observed_at_utc": "2026-12-29T01:00:00Z",
            "human_interface_available": True,
            "expected_service_health": {"fixture-ui": True, "fixture-media": True},
            "evidence_digest": "d" * 64,
        },
        "observations": [
            {
                "scenario": scenario,
                "result": "pass",
                "missing_reason": None,
                "observed_at_utc": "2026-12-29T02:00:00Z",
                "independent_human_interface_observation": True,
                "expected_service_health": {"fixture-ui": True, "fixture-media": True},
                "stable_safe_state": True,
                "configuration_policy_satisfied": True,
                "evidence_digest": "e" * 64,
                "reviewed_by_independent_observer": True,
                "independent_observation_digest": "f" * 64,
            }
            for scenario in SCENARIOS
        ],
        "acceptance": {
            "historical_failure_retained": True,
            "physical_repeat_passed": False,
            "independent_review": "not_established",
            "support_promotion": "held",
        },
    }


class TestPhysicalRecoveryEvidence(unittest.TestCase):
    def test_complete_declarations_do_not_award_acceptance(self) -> None:
        result = assess_physical_recovery(declared_observations())
        self.assertEqual(result["disposition"], "reported_independent_observations")
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["physical_qualification"], "not_established")
        self.assertEqual(result["support_promotion"], "held")

    def test_blank_template_stays_incomplete(self) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "conductor/tracks/maturity_alignment_20261229/q04-physical-recovery-template.json"
        )
        record = json.loads(path.read_text(encoding="utf-8"))
        result = assess_physical_recovery(record)
        self.assertEqual(result["disposition"], "incomplete")
        self.assertNotEqual(result["issues"], [])

    def test_operator_report_without_witness_receipt_is_unverified(self) -> None:
        record = declared_observations()
        record["observations"][0]["independent_observation_digest"] = None
        self.assertEqual(
            assess_physical_recovery(record)["disposition"],
            "reported_restoration_unverified",
        )

    def test_explicit_service_failure_overrides_pass_label_and_missing_identity(self) -> None:
        record = declared_observations()
        record["scope"]["model"] = None
        record["observations"][0]["expected_service_health"]["fixture-media"] = False
        result = assess_physical_recovery(record)
        self.assertEqual(result["disposition"], "reported_failure")
        self.assertIn("ordinary_human_access", result["reported_failed_scenarios"])

    def test_unobserved_and_skipped_cases_do_not_pass(self) -> None:
        for status in ("not_executed", "skipped", "unavailable"):
            with self.subTest(status=status):
                record = declared_observations()
                record["observations"][0]["result"] = status
                record["observations"][0]["missing_reason"] = "fixture observation unavailable"
                self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")

    def test_boolean_strings_and_numbers_are_not_observations(self) -> None:
        for value in (1, "true", None):
            with self.subTest(value=value):
                record = declared_observations()
                record["observations"][0]["stable_safe_state"] = value
                self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")

    def test_missing_expected_service_is_incomplete(self) -> None:
        record = declared_observations()
        del record["observations"][0]["expected_service_health"]["fixture-media"]
        self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")

    def test_all_required_scenarios_must_be_present_once(self) -> None:
        for change in ("missing", "duplicate", "unknown"):
            with self.subTest(change=change):
                record = declared_observations()
                if change == "missing":
                    record["observations"].pop()
                elif change == "duplicate":
                    record["observations"].append(copy.deepcopy(record["observations"][0]))
                else:
                    record["observations"][0]["scenario"] = "unrecognised-case"
                self.assertEqual(assess_physical_recovery(record)["disposition"], "invalid")

    def test_synthetic_evidence_cannot_be_physical_observations(self) -> None:
        record = declared_observations()
        record["evidence_class"] = "synthetic_fixture"
        result = assess_physical_recovery(record)
        self.assertEqual(result["disposition"], "invalid")
        self.assertEqual(result["physical_qualification"], "not_established")

    def test_missing_source_digest_or_utc_timestamp_holds_intake(self) -> None:
        for section, key, value in (
            ("scope", "tested_source_commit", "main"),
            ("scope", "tested_artifact_digest", "unbound"),
            ("current_condition", "observed_at_utc", "2026-12-29T01:00:00"),
            ("current_condition", "observed_at_utc", "2026-02-30T01:00:00Z"),
        ):
            with self.subTest(section=section, key=key, value=value):
                record = declared_observations()
                record[section][key] = value
                self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")

    def test_unavailable_firmware_digest_needs_reason(self) -> None:
        record = declared_observations()
        record["scope"]["firmware_digest"] = None
        self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")
        record["scope"]["firmware_digest_unavailable_reason"] = "Vendor UI exposes version only"
        self.assertEqual(
            assess_physical_recovery(record)["disposition"], "reported_independent_observations"
        )

    def test_receipt_cannot_self_promote_or_remove_historical_failure(self) -> None:
        for section, key, value in (
            ("acceptance", "physical_repeat_passed", True),
            ("acceptance", "historical_failure_retained", False),
            ("acceptance", "support_promotion", "approved"),
            ("historical_failure_ref", "git_blob", "a" * 40),
        ):
            with self.subTest(section=section, key=key):
                record = declared_observations()
                record[section][key] = value
                self.assertEqual(assess_physical_recovery(record)["disposition"], "invalid")

    def test_wrong_container_types_return_invalid_without_mutating_input(self) -> None:
        for key in ("scope", "current_condition", "observations", "acceptance"):
            with self.subTest(key=key):
                record = declared_observations()
                record[key] = None
                before = copy.deepcopy(record)
                self.assertEqual(assess_physical_recovery(record)["disposition"], "invalid")
                self.assertEqual(record, before)

    def test_cli_reports_failure_with_nonzero_exit_and_keeps_hold(self) -> None:
        record = declared_observations()
        record["observations"][0]["result"] = "fail"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "inert-receipt.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            output = io.StringIO()
            with patch("sys.argv", ["recovery-evidence", str(path)]), redirect_stdout(output):
                self.assertEqual(main(), 1)
            result = json.loads(output.getvalue())
        self.assertEqual(result["disposition"], "reported_failure")
        self.assertEqual(result["support_promotion"], "held")

    def test_pass_with_missing_reason_is_incomplete(self) -> None:
        record = declared_observations()
        record["observations"][0]["missing_reason"] = "observation-not-supplied"
        self.assertEqual(assess_physical_recovery(record)["disposition"], "incomplete")

    def test_cli_rejects_ambiguous_json_before_assessment(self) -> None:
        raw = json.dumps(declared_observations())
        variants = [raw.replace('"schema_version": 2', '"schema_version": 1, "schema_version": 2')]
        variants.extend(
            raw[:-1] + ', "unrecognized": ' + token + "}"
            for token in ("NaN", "Infinity", "-Infinity")
        )
        for serialized in variants:
            with self.subTest(serialized=serialized[:40]), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "inert-receipt.json"
                path.write_text(serialized, encoding="utf-8")
                output, error = io.StringIO(), io.StringIO()
                with (
                    patch("sys.argv", ["recovery-evidence", str(path)]),
                    redirect_stdout(output),
                    redirect_stderr(error),
                ):
                    self.assertEqual(main(), 2)
                self.assertEqual(output.getvalue(), "")
                self.assertIn("JSON receipt", error.getvalue())


if __name__ == "__main__":
    unittest.main()
