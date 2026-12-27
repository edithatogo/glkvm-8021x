import importlib.util
import pathlib
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("agent-kvmd.py")
spec = importlib.util.spec_from_file_location("agent_kvmd", MOD_PATH)
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestAgentPlaneHelpers(unittest.TestCase):
    def test_scale_coords_normalized_and_pixel(self) -> None:
        self.assertEqual(mod.scale_coords(0.0, 0.0, 1920, 1080), (-32768, -32768))
        self.assertEqual(mod.scale_coords(1.0, 1.0, 1920, 1080), (32767, 32767))
        mx, my = mod.scale_coords(960, 540, 1920, 1080)
        self.assertLessEqual(abs(mx), 1)
        self.assertLessEqual(abs(my), 1)

    def test_parse_crop(self) -> None:
        self.assertIsNone(mod.parse_crop(None))
        self.assertEqual(mod.parse_crop("0.1,0.2,0.3,0.4"), (0.1, 0.2, 0.3, 0.4))
        with self.assertRaises(ValueError):
            mod.parse_crop("0.1,0.2")

    def test_atx_force_gate(self) -> None:
        with self.assertRaises(PermissionError):
            mod.check_atx_force("reset", False)
        with self.assertRaises(PermissionError):
            mod.check_atx_force("power-long", False)
        mod.check_atx_force("reset", True)
        mod.check_atx_force("power-short", False)

    def test_dhash_and_dirty_rect(self) -> None:
        pixels_flat = [10] * 72
        self.assertEqual(mod.compute_dhash_from_luma(pixels_flat), "0000000000000000")
        a = [10] * (10 * 10)
        b = list(a)
        b[2 * 10 + 3] = 200
        b[2 * 10 + 4] = 200
        pct, rect = mod.compute_diff_and_rect_from_luma(a, b, 10, 10)
        self.assertAlmostEqual(pct, 2.0)
        assert rect is not None
        self.assertAlmostEqual(rect["rx"], 0.3)
        self.assertAlmostEqual(rect["ry"], 0.2)
        self.assertAlmostEqual(rect["rw"], 0.2)
        self.assertAlmostEqual(rect["rh"], 0.1)


if __name__ == "__main__":
    unittest.main()
