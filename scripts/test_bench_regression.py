import importlib.util
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
spec = importlib.util.spec_from_file_location(
    "bench_regression", pathlib.Path(__file__).with_name("bench_regression.py")
)
assert spec
assert spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestBenchRegression(unittest.TestCase):
    def test_check_flags_exceeded_missing_and_ok(self) -> None:
        gate = {"a": {"mem_peak_kib": 10.0}, "b": {"mem_peak_kib": 10.0}}
        measured = {"a": {"mem_peak_kib": 11.0}}
        out = mod.check(measured, gate)
        self.assertEqual(len(out), 2)
        self.assertTrue(any("exceeds ceiling" in v for v in out))
        self.assertTrue(any("not measured" in v for v in out))
        self.assertEqual(mod.check({"a": {"mem_peak_kib": 1.0}}, {"a": {"mem_peak_kib": 10.0}}), [])
        self.assertTrue(mod.check({"a": {}}, {"a": {"mem_peak_kib": 10.0}}))

    def test_committed_gate_passes_on_current_code(self) -> None:
        self.assertEqual(mod.main(["--trials", "3", "--iterations", "20"]), 0)


if __name__ == "__main__":
    unittest.main()
