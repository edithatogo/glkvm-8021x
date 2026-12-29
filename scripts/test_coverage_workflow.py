"""Keep coverage test execution separate from OIDC-backed report publication."""

import re
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/coverage.yml"


def job(text: str, name: str) -> str:
    match = re.search(rf"(?ms)^  {re.escape(name)}:\n(.*?)(?=^  [a-z][a-z-]*:\n|\Z)", text)
    if match is None:
        raise AssertionError(f"missing coverage job: {name}")
    return match.group(1)


class CoverageWorkflowBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_test_jobs_cannot_mint_publication_tokens(self):
        for name in ("rust-coverage", "python-coverage"):
            with self.subTest(job=name):
                producer = job(self.workflow, name)
                self.assertNotIn("id-token:", producer)
                self.assertNotIn("codecov/codecov-action@", producer)
                self.assertIn("contents: read", producer)
                self.assertIn("artifact_id: ${{ steps.report.outputs.artifact-id }}", producer)
                self.assertIn("if-no-files-found: error", producer)

    def test_publisher_consumes_both_exact_artifact_ids(self):
        publisher = job(self.workflow, "publish-coverage")
        self.assertIn("needs: [rust-coverage, python-coverage]", publisher)
        for name in ("rust-coverage", "python-coverage"):
            self.assertIn(f"${{{{ needs.{name}.outputs.artifact_id }}}}", publisher)
        self.assertIn("artifact-ids: ${{ matrix.artifact_id }}", publisher)
        self.assertNotIn("pattern:", publisher)
        self.assertIn("id-token: write", publisher)

    def test_publisher_has_no_repository_command_execution(self):
        publisher = job(self.workflow, "publish-coverage")
        self.assertNotRegex(publisher, r"(?m)^\s+(?:- )?run:")
        self.assertIn("plugins: noop", publisher)
        self.assertIn("disable_search: true", publisher)
        self.assertIn("persist-credentials: false", publisher)
        self.assertIn("use_oidc: true", publisher)
        self.assertIn("fail_ci_if_error: false", publisher)
        self.assertNotIn("pull_request_target", self.workflow)

    def test_existing_measurement_gates_remain_enabled(self):
        producer = job(self.workflow, "rust-coverage")
        self.assertIn("cargo llvm-cov --locked --all-targets --fail-under-lines 50", producer)
        python = job(self.workflow, "python-coverage")
        suites = (
            "agent-plane",
            "bench",
            "scripts",
            "testbed/kvm-sim",
            "testbed/vm",
            "testbed/upstream",
        )
        for suite in suites:
            self.assertIn(f"-m unittest discover -s {suite}", python)


if __name__ == "__main__":
    unittest.main()
