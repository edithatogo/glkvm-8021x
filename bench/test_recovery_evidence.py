"""Inert fixture tests for historical recovery observation classification."""

from __future__ import annotations

import unittest

from bench.recovery_evidence import classify_recovery


class TestRecoveryObservation(unittest.TestCase):
    def test_historical_restoration_failure(self) -> None:
        observation = {
            "restored_human": False,
            "restore_services": {"gl_pion": False, "janus": False, "kvmd_media": True},
        }
        self.assertEqual(classify_recovery(observation), "reported_failure")

    def test_service_failure_overrides_restoration_flag(self) -> None:
        observation = {
            "restored_human": True,
            "restore_services": {"gl_pion": True, "janus": False, "kvmd_media": True},
        }
        self.assertEqual(classify_recovery(observation), "reported_failure")

    def test_all_true_is_unverified_not_qualified(self) -> None:
        observation = {
            "restored_human": True,
            "restore_services": {"gl_pion": True, "janus": True, "kvmd_media": True},
        }
        self.assertEqual(classify_recovery(observation), "reported_restoration_unverified")

    def test_missing_services_are_not_success(self) -> None:
        self.assertEqual(
            classify_recovery({"restored_human": True, "restore_services": {}}),
            "incomplete",
        )

    def test_absent_observation_is_incomplete(self) -> None:
        self.assertEqual(classify_recovery({}), "incomplete")

    def test_string_and_integer_are_not_boolean_observations(self) -> None:
        observation = {
            "restored_human": "true",
            "restore_services": {"gl_pion": 1, "janus": True, "kvmd_media": True},
        }
        self.assertEqual(classify_recovery(observation), "incomplete")

    def test_missing_human_observation_does_not_hide_explicit_service_failure(self) -> None:
        self.assertEqual(
            classify_recovery({"restore_services": {"janus": False}}), "reported_failure"
        )

    def test_non_mapping_services_are_incomplete(self) -> None:
        self.assertEqual(
            classify_recovery({"restored_human": True, "restore_services": []}), "incomplete"
        )


if __name__ == "__main__":
    unittest.main()
