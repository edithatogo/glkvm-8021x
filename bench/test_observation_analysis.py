"""Offline synthetic checks for sampling units, missingness and uncertainty."""

from __future__ import annotations

import copy
import json
import pathlib
import tempfile
import unittest

from bench import measurement_evidence as evidence
from bench import report


def observation_fixture(count: int = 6) -> dict:
    """A declared synthetic dataset, never a physical execution receipt."""
    return {
        "schema_version": 1,
        "evidence_class": "synthetic",
        "source_commit": "a" * 40,
        "protocol_sha256": "b" * 64,
        "environment_sha256": "c" * 64,
        "independence": "declared_independent_units",
        "sampling_unit_definition": "One independently generated fixture unit",
        "sample_size_rationale": "Six units exercise the finite 95% interval boundary",
        "order_and_warmup_policy": "No acquisition; deterministic fixture order",
        "condition_definition": "fixture-a is one fixed synthetic condition",
        "measurement_uncertainty_ms": None,
        "observations": [
            {
                "observation_id": f"obs-{i}",
                "condition_id": "fixture-a",
                "unit_id": f"unit-{i}",
                "status": "observed",
                "value_ms": float(i * 10),
                "missing_reason": None,
            }
            for i in range(1, count + 1)
        ],
    }


class TestObservationAnalysis(unittest.TestCase):
    def test_exact_median_interval_at_six_units(self) -> None:
        result = evidence.analyze_observations(observation_fixture())
        group = result["conditions"][0]
        self.assertEqual(group["observed_count"], 6)
        self.assertEqual(group["observed_unit_count"], 6)
        self.assertEqual(group["median_of_unit_medians_ms"], 35.0)
        self.assertEqual(group["median_ci95_ms"], [10.0, 60.0])
        self.assertEqual(group["ci_coverage_lower_bound"], 0.96875)
        self.assertFalse(result["physical_performance_qualified"])
        self.assertFalse(result["independence_verified"])
        self.assertIsNone(result["measurement_uncertainty_ms"])

    def test_exact_order_statistics_for_twenty_units(self) -> None:
        group = evidence.analyze_observations(observation_fixture(20))["conditions"][0]
        self.assertEqual(group["median_ci95_ms"], [60.0, 150.0])
        self.assertAlmostEqual(group["ci_coverage_lower_bound"], 0.9586105346679688)

    def test_five_units_withhold_a_finite_95_percent_interval(self) -> None:
        group = evidence.analyze_observations(observation_fixture(5))["conditions"][0]
        self.assertIsNone(group["median_ci95_ms"])
        self.assertEqual(group["ci_withheld_reason"], "fewer_than_six_observed_units")

    def test_repeated_measurements_do_not_increase_independent_unit_count(self) -> None:
        dataset = observation_fixture(20)
        for row in dataset["observations"]:
            row["unit_id"] = "one-unit"
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertEqual(group["observed_count"], 20)
        self.assertEqual(group["observed_unit_count"], 1)
        self.assertEqual(group["median_of_unit_medians_ms"], 105.0)
        self.assertIsNone(group["median_ci95_ms"])

    def test_units_are_equally_weighted_despite_unequal_repeats(self) -> None:
        dataset = observation_fixture(3)
        for i in range(10):
            row = dict(dataset["observations"][0], observation_id=f"repeat-{i}", value_ms=0)
            dataset["observations"].append(row)
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertEqual(group["median_of_unit_medians_ms"], 20)
        self.assertEqual(group["observed_unit_count"], 3)

    def test_missingness_preserved_zero_observed_and_inference_withheld(self) -> None:
        dataset = observation_fixture()
        dataset["observations"][0]["value_ms"] = 0
        for status in ("skipped", "unavailable", "failed", "not_attempted"):
            dataset["observations"].append(
                {
                    "observation_id": f"missing-{status}",
                    "condition_id": "fixture-a",
                    "unit_id": f"unit-{status}",
                    "status": status,
                    "value_ms": None,
                    "missing_reason": "fixture_missing",
                }
            )
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertEqual(group["listed_count"], 10)
        self.assertEqual(group["attempted_count"], 8)
        self.assertEqual(group["observed_count"], 6)
        self.assertEqual(group["missing_count"], 4)
        self.assertEqual(group["missing_reason_counts"], {"fixture_missing": 4})
        self.assertEqual(group["minimum_ms"], 0)
        self.assertIsNone(group["median_ci95_ms"])
        self.assertEqual(group["ci_withheld_reason"], "missing_observations")

    def test_unknown_independence_holds_inference(self) -> None:
        dataset = observation_fixture()
        dataset["independence"] = "unknown"
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertIsNone(group["median_ci95_ms"])
        self.assertEqual(group["ci_withheld_reason"], "independence_not_declared")

    def test_unequal_repeat_protocol_holds_inference(self) -> None:
        dataset = observation_fixture()
        dataset["observations"].append(
            dict(dataset["observations"][0], observation_id="repeat-extra")
        )
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertIsNone(group["median_ci95_ms"])
        self.assertEqual(group["ci_withheld_reason"], "unequal_repeat_counts")

    def test_unsupported_fields_cannot_silently_change_the_observation_contract(self) -> None:
        dataset = observation_fixture()
        dataset["observations"][0]["evidence_class"] = "physical"
        with self.assertRaises(ValueError):
            evidence.analyze_observations(dataset)
        dataset = observation_fixture()
        dataset["units"] = "seconds"
        with self.assertRaises(ValueError):
            evidence.analyze_observations(dataset)

    def test_invalid_observation_report_creates_no_partial_output(self) -> None:
        dataset = observation_fixture()
        dataset["observations"][0]["value_ms"] = -1
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "output"
            with self.assertRaises(ValueError):
                report.write_reports({"benchmark_observations": dataset}, out)
            self.assertFalse(out.exists())

    def test_conditions_remain_separate_without_comparative_ranking(self) -> None:
        dataset = observation_fixture()
        for row in copy.deepcopy(dataset["observations"]):
            row.update(observation_id=f"other-{row['observation_id']}", condition_id="fixture-b")
            dataset["observations"].append(row)
        result = evidence.analyze_observations(dataset)
        self.assertEqual([g["observed_count"] for g in result["conditions"]], [6, 6])
        self.assertFalse(result["comparative_claims_qualified"])

    def test_identity_and_determinism_do_not_modify_input(self) -> None:
        dataset = observation_fixture()
        original = copy.deepcopy(dataset)
        result = evidence.analyze_observations(dataset)
        self.assertEqual(result, evidence.analyze_observations(dataset))
        self.assertEqual(dataset, original)
        self.assertRegex(result["input_canonical_sha256"], r"^[0-9a-f]{64}$")
        dataset["protocol_sha256"] = "d" * 64
        self.assertNotEqual(
            result["input_canonical_sha256"],
            evidence.analyze_observations(dataset)["input_canonical_sha256"],
        )

    def test_invalid_observations_and_metadata_are_rejected(self) -> None:
        for value in (True, -1, float("nan"), float("inf"), "1", None):
            with self.subTest(value=value):
                dataset = observation_fixture()
                dataset["observations"][0]["value_ms"] = value
                with self.assertRaises(ValueError):
                    evidence.analyze_observations(dataset)
        for key, value in (
            ("schema_version", True),
            ("source_commit", "main"),
            ("protocol_sha256", ""),
            ("evidence_class", "verified"),
            ("independence", True),
            ("sample_size_rationale", ""),
            ("measurement_uncertainty_ms", -1),
            ("observations", {}),
        ):
            with self.subTest(key=key):
                dataset = observation_fixture()
                dataset[key] = value
                with self.assertRaises(ValueError):
                    evidence.analyze_observations(dataset)

    def test_duplicate_or_inconsistent_rows_are_rejected(self) -> None:
        dataset = observation_fixture()
        dataset["observations"].append(dict(dataset["observations"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            evidence.analyze_observations(dataset)
        for key, value in (
            ("status", "skipped"),
            ("missing_reason", "fixture_missing"),
            ("unit_id", ""),
            ("condition_id", "inconsistent\ncondition"),
        ):
            with self.subTest(key=key):
                dataset = observation_fixture()
                dataset["observations"][0][key] = value
                with self.assertRaises(ValueError):
                    evidence.analyze_observations(dataset)

    def test_empty_and_all_missing_conditions_have_no_estimate(self) -> None:
        dataset = observation_fixture(0)
        self.assertEqual(evidence.analyze_observations(dataset)["conditions"], [])
        dataset = observation_fixture(1)
        dataset["observations"][0].update(
            status="unavailable", value_ms=None, missing_reason="fixture_missing"
        )
        group = evidence.analyze_observations(dataset)["conditions"][0]
        self.assertIsNone(group["median_of_unit_medians_ms"])
        self.assertIsNone(group["minimum_ms"])
        self.assertIsNone(group["median_ci95_ms"])

    def test_renderer_exposes_evidence_boundaries_and_missingness(self) -> None:
        md = report.render_markdown({"benchmark_observations": observation_fixture()})
        self.assertIn("Offline observation assessment", md)
        self.assertIn("synthetic", md)
        self.assertIn("declarations are not independently verified", md)
        self.assertIn("10.00–60.00", md)
        self.assertIn("96.88%", md)
        self.assertIn("Physical and comparative performance qualification: held", md)


class TestTaskSummaryDisplay(unittest.TestCase):
    def test_task_csv_bytes_column_uses_bytes_not_kibibytes(self) -> None:
        profile = {
            "name": "fixture",
            "status": "ok",
            "successful_steps": 1,
            "total_steps": 1,
            "total_wall_seconds": 1.0,
            "efficiency": {"eam": 60.0, "kb_per_action": 1.5, "tokens_per_action": 2.0},
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            report.write_reports({"tier_b": {"profiles": [profile]}}, out)
            self.assertIn(
                "tier_b,fixture,,ok,,,1536.0,2.0",
                (out / "summary.csv").read_text(encoding="utf-8"),
            )

    def test_skipped_task_is_missing_in_markdown_and_csv(self) -> None:
        profile = {
            "name": "fixture",
            "mode": "human",
            "status": "skipped_hid_offline",
            "successful_steps": 0,
            "total_steps": 5,
            "total_wall_seconds": 0.0,
            "efficiency": {"eam": 0, "kb_per_action": 0, "tokens_per_action": 0},
        }
        data = {"tier_b": {"profiles": [profile]}}
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            report.write_reports(data, out)
            md = (out / "report.md").read_text(encoding="utf-8")
            self.assertIn("| skipped_hid_offline | n/a | n/a/5 | n/a | n/a | n/a |", md)
            self.assertIn(
                "tier_b,fixture,human,skipped_hid_offline,,,,",
                (out / "summary.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(json.loads((out / "report.json").read_text()), data)

    def test_measured_zero_successes_are_not_missing(self) -> None:
        view = evidence.task_view(
            {
                "status": "ok",
                "successful_steps": 0,
                "total_steps": 5,
                "total_wall_seconds": 10.0,
                "efficiency": {"eam": 0, "kb_per_action": None, "tokens_per_action": None},
            }
        )
        self.assertEqual(view["successful_steps"], 0)
        self.assertEqual(view["efficiency"]["eam"], 0)
        self.assertEqual(view["total_wall_seconds"], 10.0)

    def test_invalid_counts_or_nonfinite_task_values_are_not_measurements(self) -> None:
        view = evidence.task_view(
            {
                "status": "ok",
                "successful_steps": True,
                "total_steps": 5,
                "total_wall_seconds": float("inf"),
                "efficiency": {"eam": float("nan")},
            }
        )
        self.assertIsNone(view["successful_steps"])
        self.assertIsNone(view["total_wall_seconds"])
        self.assertIsNone(view["efficiency"]["eam"])

    def test_unknown_or_zero_denominators_do_not_establish_efficiency(self) -> None:
        for elapsed in (None, 0, float("inf")):
            with self.subTest(elapsed=elapsed):
                view = evidence.task_view(
                    {
                        "status": "ok",
                        "successful_steps": 0,
                        "total_steps": 5,
                        "total_wall_seconds": elapsed,
                        "efficiency": {"eam": 12, "kb_per_action": 0, "tokens_per_action": 0},
                    }
                )
                self.assertIsNone(view["efficiency"]["eam"])
                self.assertIsNone(view["efficiency"]["kb_per_action"])
                self.assertIsNone(view["efficiency"]["tokens_per_action"])


if __name__ == "__main__":
    unittest.main()
