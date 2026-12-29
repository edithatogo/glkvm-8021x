"""Inert fixtures for distinguishing observed and missing measurements."""

from __future__ import annotations

import unittest

from bench.measurement_evidence import capture_view


class TestCaptureView(unittest.TestCase):
    def test_unavailable_zeros_are_not_measurements(self) -> None:
        row = {
            "status": "unavailable",
            "latency": {"count": 0, "p50_ms": 0, "p95_ms": 0, "mean_ms": 0},
            "bytes_mean": 0,
            "tokens_mean": 0,
        }
        view = capture_view(row)
        self.assertEqual(view["measurement_status"], "unavailable")
        self.assertEqual(view["sample_count"], 0)
        self.assertIsNone(view["latency"]["p50_ms"])
        self.assertIsNone(view["bytes_mean"])
        self.assertEqual(row["latency"]["p50_ms"], 0)

    def test_skipped_measurements_remain_missing(self) -> None:
        view = capture_view({"status": "skipped_no_playwright", "latency": {"count": 0}})
        self.assertEqual(view["measurement_status"], "skipped")
        self.assertIsNone(view["latency"]["mean_ms"])

    def test_measured_zero_is_preserved(self) -> None:
        view = capture_view(
            {
                "status": "ok",
                "latency": {"count": 5, "p50_ms": 1.0, "p95_ms": 2.0, "mean_ms": 1.2},
                "bytes_mean": 0,
                "tokens_mean": 0,
            }
        )
        self.assertEqual(view["measurement_status"], "reported_summary")
        self.assertEqual(view["sample_count"], 5)
        self.assertEqual(view["bytes_mean"], 0)
        self.assertEqual(view["tokens_mean"], 0)

    def test_missing_count_is_incomplete(self) -> None:
        view = capture_view({"status": "ok", "latency": {"p50_ms": 12.0}})
        self.assertEqual(view["measurement_status"], "incomplete")
        self.assertIsNone(view["latency"]["p50_ms"])
        self.assertIsNone(view["sample_count"])

    def test_boolean_count_is_not_sample_count(self) -> None:
        view = capture_view({"status": "ok", "latency": {"count": True, "p50_ms": 1}})
        self.assertEqual(view["measurement_status"], "incomplete")
        self.assertIsNone(view["sample_count"])

    def test_nonfinite_or_negative_values_are_missing(self) -> None:
        view = capture_view(
            {
                "status": "ok",
                "latency": {"count": 2, "p50_ms": float("nan"), "p95_ms": -1},
                "bytes_mean": True,
                "tokens_mean": float("inf"),
            }
        )
        self.assertEqual(view["measurement_status"], "incomplete")
        self.assertIsNone(view["latency"]["p50_ms"])
        self.assertIsNone(view["latency"]["p95_ms"])
        self.assertIsNone(view["bytes_mean"])
        self.assertIsNone(view["tokens_mean"])

    def test_summary_does_not_establish_raw_observations(self) -> None:
        view = capture_view({"status": "ok", "latency": {"count": 5, "p50_ms": 1.0}})
        self.assertEqual(view["measurement_status"], "incomplete")
        self.assertEqual(view["sample_count"], 5)
        self.assertFalse(view["raw_observations_established"])


if __name__ == "__main__":
    unittest.main()
