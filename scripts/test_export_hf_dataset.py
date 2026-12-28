from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from scripts import export_hf_dataset


class TestExportHfDataset(unittest.TestCase):
    def test_export_dataset_writes_privacy_clean_jsonl_with_source(self) -> None:
        sample = {
            "timestamp_utc": "20261228-000000",
            "source": "hardware",
            "device_profile": "GL-RM1V2 / RV1126BP",
            "mock": False,
            "tier_a": {
                "modes": {"agent": {"cpu_pct": 9.5, "mem_available_mib": 800.0, "temp_c": 45.0}},
                "captures": [
                    {
                        "method": "ipkvm_snapshot",
                        "mode": "agent",
                        "status": "ok",
                        "latency": {"p50_ms": 276.7, "p95_ms": 361.7, "mean_ms": 286.3},
                        "bytes_mean": 428413.0,
                        "tokens_mean": 2125.0,
                    }
                ],
            },
        }
        with tempfile.TemporaryDirectory() as td:
            bdir = pathlib.Path(td) / "baselines"
            bdir.mkdir()
            (bdir / "rm1v2.json").write_text(json.dumps(sample), encoding="utf-8")
            out = pathlib.Path(td) / "dataset.jsonl"
            rc = export_hf_dataset.main(["--baselines-dir", str(bdir), "--out", str(out)])
            self.assertEqual(rc, 0)
            lines = out.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 1)
            row = json.loads(lines[0])
            self.assertEqual(row["source"], "hardware")
            self.assertEqual(row["method"], "ipkvm_snapshot")
            self.assertEqual(row["cpu_pct"], 9.5)


if __name__ == "__main__":
    unittest.main()
