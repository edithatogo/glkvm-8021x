"""Evidence labels for inert standalone legacy report sections."""

import copy
import unittest

from bench.report import render_markdown


class TestLegacyReportEvidence(unittest.TestCase):
    def test_standalone_synthetic_sections_keep_their_evidence_class(self) -> None:
        for section in ("soak", "fault_matrix", "chaos"):
            for declaration in ({"mock": True}, {"source": "mock"}):
                data = {**declaration, section: {"status": "fixture"}}
                before = copy.deepcopy(data)
                with self.subTest(section=section, declaration=declaration):
                    text = render_markdown(data)
                    self.assertIn("synthetic", text)
                    self.assertIn("Physical performance qualification: not established", text)
                    self.assertEqual(data, before)

    def test_nested_mock_declaration_is_visible_without_a_top_level_declaration(self) -> None:
        self.assertIn("synthetic", render_markdown({"soak": {"mock": True}}))

    def test_missing_or_hardware_declaration_never_establishes_physical_qualification(self) -> None:
        for declaration in ({}, {"mock": False}, {"source": "hardware", "mock": False}):
            with self.subTest(declaration=declaration):
                text = render_markdown({**declaration, "chaos": {"events": []}})
                self.assertIn("unverified", text)
                self.assertIn("Physical performance qualification: not established", text)

    def test_legacy_soak_reports_count_and_withholds_tail_inference(self) -> None:
        for count, value in ((40, 10.0), (1, 0.0)):
            latency = {"count": count, "p50_ms": value, "p99_ms": value, "p999_ms": value}
            with self.subTest(count=count):
                text = render_markdown({"mock": True, "soak": {"latency": latency}})
                self.assertIn("| n | p50 (ms)", text)
                self.assertIn(f"| {count} | {value:.2f} |", text)
                self.assertIn("descriptive", text)
                self.assertIn("independent", text)
                self.assertIn("Tail inference is not established", text)

    def test_zero_missing_or_invalid_sample_count_withholds_numeric_quantiles(self) -> None:
        for count in (0, None, True, 1.0, -1, "2"):
            latency = {"p50_ms": 0.0, "p95_ms": 10.0, "p99_ms": 20.0, "p999_ms": 30.0}
            data = {"mock": True, "soak": {"latency": {**latency, "count": count}}}
            before = copy.deepcopy(data)
            with self.subTest(count=count):
                text = render_markdown(data)
                displayed_count = "0" if type(count) is int and count == 0 else "n/a"
                self.assertIn(f"| {displayed_count} | n/a | n/a | n/a | n/a |", text)
                self.assertEqual(data, before)


if __name__ == "__main__":
    unittest.main()
