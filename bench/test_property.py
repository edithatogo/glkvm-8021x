"""Hypothesis property tests for bench metrics (skipped without hypothesis)."""

from __future__ import annotations

import importlib.util
import unittest

HAS_HYPOTHESIS = importlib.util.find_spec("hypothesis") is not None

if HAS_HYPOTHESIS:
    from hypothesis import HealthCheck, given, settings  # ty: ignore[import-not-found]
    from hypothesis import strategies as st  # ty: ignore[import-not-found]

    from bench import metrics

    FAST = settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])

    class TestMetricProperties(unittest.TestCase):
        @FAST
        @given(st.lists(st.floats(0, 1e6, allow_nan=False), min_size=1, max_size=200))
        def test_latency_percentiles_are_monotonic(self, samples: list[float]) -> None:
            s = metrics.compute_latency_stats(samples)
            self.assertLessEqual(s["p50_ms"], s["p95_ms"] + 1e-6)
            self.assertLessEqual(s["p95_ms"], s["p99_ms"] + 1e-6)
            self.assertLessEqual(s["p99_ms"], s["p999_ms"] + 1e-6)
            self.assertGreaterEqual(s["p50_ms"], min(samples) - 1e-3)

        @FAST
        @given(st.text(max_size=40), st.text(max_size=40))
        def test_ocr_error_rates_bounded_and_zero_on_identity(self, ref: str, hyp: str) -> None:
            self.assertEqual(metrics.compute_ocr_accuracy(ref, ref), {"cer": 0.0, "wer": 0.0})
            r = metrics.compute_ocr_accuracy(ref, hyp)
            self.assertGreaterEqual(r["cer"], 0.0)
            self.assertGreaterEqual(r["wer"], 0.0)


if __name__ == "__main__":
    unittest.main()
