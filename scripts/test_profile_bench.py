from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from scripts import profile_bench


class TestProfileBench(unittest.TestCase):
    def test_profile_bench_and_agent_plane_emit_valid_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "profile.json"
            rc = profile_bench.main(["--trials", "2", "--iterations", "5", "--out", str(out)])
            self.assertEqual(rc, 0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["schema_version"], 1)
            self.assertEqual(len(payload["profiles"]), 2)
            for prof in payload["profiles"]:
                self.assertGreaterEqual(prof["mem_peak_kib"], 0.0)
                self.assertGreater(len(prof["top_functions"]), 0)


if __name__ == "__main__":
    unittest.main()
