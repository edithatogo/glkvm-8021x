"""Keep the public maintenance contract independent from the observer."""

import re
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/local-agent-maintenance.yml"


class TestMaintenanceWorkflow(unittest.TestCase):
    def test_owner_dispatch_and_pin(self) -> None:
        caller = WORKFLOW.read_text(encoding="utf-8")
        events, jobs = caller.split("\npermissions:\n  contents: read\n")
        triggers = events.split("\non:\n")[1]
        self.assertEqual(re.findall(r"^  ([\w-]+):", triggers, re.MULTILINE), ["workflow_dispatch"])
        self.assertIn("github.event.repository.private == false &&", jobs)
        self.assertIn("github.actor_id == github.repository_owner_id &&", jobs)
        self.assertIn("github.triggering_actor == github.repository_owner &&", jobs)
        self.assertIn("github.event.repository.default_branch", jobs)
        (pin,) = re.findall(r"local-agent-maintenance\.yml@([0-9a-f]{40})$", jobs, re.MULTILINE)
        self.assertIn(f"standards_ref: '{pin}'", jobs)
        self.assertNotIn("secrets:", jobs)

    def test_both_publishing_switches_default_to_preview(self) -> None:
        caller = WORKFLOW.read_text(encoding="utf-8")
        for name, default in (("dry_run", "true"), ("allow_write_branch", "false")):
            block = caller.split(f"      {name}:\n", 1)[1]
            self.assertEqual(block.split("default: ", 1)[1].splitlines()[0], default)
        self.assertIn("dry_run: ${{ inputs.dry_run != false }}", caller)
        self.assertIn("allow_write_branch: ${{ inputs.allow_write_branch == true }}", caller)
