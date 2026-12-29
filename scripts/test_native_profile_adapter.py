"""Consumer adoption of pinned upstream inert fixtures; no native execution claims."""

import copy
import json
import pathlib
import tempfile
import unittest
from typing import Any

import test_native_release_profile as fixtures
from native_profile_adapter import verify_candidate
from native_release_evidence import aggregate, build_receipt, read_json, write_json
from release_supply_chain import SupplyChainError

REGISTRY_PATH = pathlib.Path(__file__).resolve().parents[1] / "conductor/platform-targets.json"
HELD_FLAGS = (
    "publish_authorized",
    "write_authorized",
    "hosted_attestation_verified",
    "production_support_approved",
    "inventory_completeness_verified",
    "license_compliance_verified",
    "independent_reproducibility_verified",
)
OPEN_GATES = {
    "native_execution",
    "immutable_artifact_transport",
    "inventory_completeness",
    "license_review",
    "independent_provenance_verification",
    "independent_rebuild",
    "minimum_runtime_and_package_lifecycle",
    "consumer_support_acceptance",
    "publication_authorization",
}


class TestNativeProfileAdapter(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = read_json(REGISTRY_PATH)
        self.document, self.inputs = fixtures.aggregate_fixture()
        self.context = {
            **fixtures.SOURCE,
            "workflow_ref": (
                f"{fixtures.SOURCE['repository']}/.github/workflows/release.yml"
                f"@refs/tags/{fixtures.SOURCE['tag']}"
            ),
            "workflow_sha": fixtures.SOURCE["commit"],
            "run_id": str(fixtures.RUN["id"]),
            "run_attempt": str(fixtures.RUN["attempt"]),
        }

    def verify(self, document: dict[str, Any] | None = None, /, **overrides: Any) -> dict[str, Any]:
        raw = fixtures.encoded(self.document if document is None else document)
        arguments = {
            "target_inputs": self.inputs,
            "registry": self.registry,
            "context": self.context,
            "expected_digest": fixtures.digest(raw),
            "trusted_builder_ids": [fixtures.BUILDER],
            "not_before": fixtures.NOT_BEFORE,
            "now": fixtures.NOW,
        }
        arguments.update(overrides)
        return verify_candidate(raw, **arguments)

    def test_actual_registry_eight_target_fixture_verifies_with_all_holds(self) -> None:
        before = copy.deepcopy((self.document, self.inputs, self.context, self.registry))
        result = self.verify()
        self.assertEqual(result["targets_verified"], sorted(fixtures.TARGETS))
        self.assertEqual(len(result["targets"]), 8)
        self.assertIs(result["immutable_transport_verified"], False)
        for verdict in [result, *result["targets"]]:
            self.assertEqual(verdict["status"], "held")
            self.assertEqual(verdict["slsa_level_claim"], "none")
            self.assertEqual(verdict["evidence_class"], "offline_byte_and_contract_consistency")
            self.assertEqual(set(verdict["hosted_gates_open"]), OPEN_GATES)
            for flag in HELD_FLAGS:
                self.assertIs(verdict[flag], False)
        for target in result["targets"]:
            self.assertEqual(target["inventory_evidence_class"], "synthetic_fixture")
            self.assertTrue(target["inventory_known_gaps"])
        self.assertEqual((self.document, self.inputs, self.context, self.registry), before)

    def test_source_and_integer_run_context_come_from_caller(self) -> None:
        changes = {
            "repository": "fixture/another",
            "commit": "c" * 40,
            "tag": "v2.0.0",
            "run_id": "102",
            "run_attempt": "3",
        }
        for key, value in changes.items():
            context = {**self.context, key: value}
            context["workflow_sha"] = context["commit"]
            context["workflow_ref"] = (
                f"{context['repository']}/.github/workflows/release.yml@refs/tags/{context['tag']}"
            )
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(SupplyChainError, "^invalid_native_aggregate$"),
            ):
                self.verify(context=context)

    def test_existing_consumer_workflow_validation_is_required(self) -> None:
        incomplete = dict(self.context)
        del incomplete["workflow_ref"]
        cases = [
            (incomplete, "incomplete workflow context"),
            ({**self.context, "run_id": "01"}, "invalid run identity"),
            ({**self.context, "workflow_sha": "c" * 40}, "workflow/source mismatch"),
            ({**self.context, "workflow_ref": "other"}, "unexpected signing workflow declaration"),
        ]
        for context, reason in cases:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, f"^{reason}$"):
                self.verify(context=context)

    def test_missing_extra_and_substituted_supplied_targets_are_rejected(self) -> None:
        first = fixtures.TARGETS[0]
        missing = {key: value for key, value in self.inputs.items() if key != first}
        unexpected = "riscv64gc-unknown-linux-gnu"
        cases = {
            "missing": missing,
            "extra": {**self.inputs, unexpected: self.inputs[first]},
            "substituted": {**missing, unexpected: self.inputs[first]},
        }
        for name, inputs in cases.items():
            with (
                self.subTest(case=name),
                self.assertRaisesRegex(SupplyChainError, "^native_aggregate_target_set_mismatch$"),
            ):
                self.verify(target_inputs=inputs)

    def test_caller_registry_is_authoritative_over_bundle_target_declarations(self) -> None:
        missing = copy.deepcopy(self.registry)
        missing["targets"] = [
            row for row in missing["targets"] if row["triple"] != fixtures.TARGETS[0]
        ]
        extra = copy.deepcopy(self.registry)
        extra["targets"].append(
            {
                "triple": "riscv64gc-unknown-linux-gnu",
                "scope": "host_cli_mcp",
                "tier": "primary",
                "moscow": "Must",
            }
        )
        for registry in (missing, extra):
            with (
                self.subTest(target_count=len(registry["targets"])),
                self.assertRaisesRegex(SupplyChainError, "^invalid_native_aggregate$"),
            ):
                self.verify(registry=registry)

    def test_empty_and_duplicate_required_registry_targets_are_rejected(self) -> None:
        primary = next(row for row in self.registry["targets"] if row["tier"] == "primary")
        for targets in ([], [primary, primary]):
            with (
                self.subTest(target_count=len(targets)),
                self.assertRaisesRegex(
                    ValueError, "^empty or duplicate required target declaration$"
                ),
            ):
                self.verify(registry={"targets": targets})

    def test_caller_digest_builder_and_freshness_policy_are_preserved(self) -> None:
        cases = [
            ({"expected_digest": "0" * 64}, "digest_mismatch"),
            ({"trusted_builder_ids": ["https://example.invalid/builder"]}, "builder_id_mismatch"),
            ({"not_before": fixtures.NOW}, "outside_freshness_window"),
        ]
        for overrides, reason in cases:
            with (
                self.subTest(reason=reason),
                self.assertRaisesRegex(SupplyChainError, f"^{reason}$"),
            ):
                self.verify(**overrides)

    def test_changed_sidecar_bytes_preserve_upstream_failure_reason(self) -> None:
        inputs = copy.deepcopy(self.inputs)
        first = inputs[fixtures.TARGETS[0]]
        contract = json.loads(first["contract"])
        first["files"][contract["sbom"]["filename"]] += b" "
        with self.assertRaisesRegex(SupplyChainError, "^native_evidence_digest_mismatch$"):
            self.verify(target_inputs=inputs)

    def test_input_declarations_cannot_authorize_publication_or_hosted_trust(self) -> None:
        for flag in ("publish_authorized", "write_authorized", "hosted_attestation_verified"):
            document = copy.deepcopy(self.document)
            document["intake"][flag] = True
            with (
                self.subTest(flag=flag),
                self.assertRaisesRegex(SupplyChainError, "^invalid_native_aggregate$"),
            ):
                self.verify(document)

    def test_complete_source_lock_only_staging_cannot_be_relabelled_as_native_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            incoming = pathlib.Path(temporary)
            for target in fixtures.TARGETS:
                directory = incoming / target
                directory.mkdir()
                stem = f"ipkvm-{self.context['tag']}-{target}"
                member = "ipkvm.exe" if "-windows-" in target else "ipkvm"
                (directory / f"{stem}.tar.gz").write_bytes(
                    fixtures.archive_bytes([(member, b"INERT; NEVER EXECUTE\n")], "tar.gz")
                )
                write_json(
                    directory / f"{stem}.source-lock.cdx.json",
                    {"bomFormat": "CycloneDX", "components": []},
                )
                write_json(
                    directory / "target.json", build_receipt(directory, target, self.context)
                )
            staged = aggregate(incoming, REGISTRY_PATH, self.context)
        self.assertEqual(staged["missing_targets"], [])
        self.assertEqual(staged["publication"], {"authorized": False, "status": "held"})
        for profile in (staged["profile"], "native_binary_archive_aggregate/v1"):
            with (
                self.subTest(profile=profile),
                self.assertRaisesRegex(SupplyChainError, "^invalid_native_aggregate$"),
            ):
                self.verify({**staged, "profile": profile}, target_inputs={})


if __name__ == "__main__":
    unittest.main()
