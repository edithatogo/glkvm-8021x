import importlib.util
import pathlib
import struct
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("hid_verifier.py")
spec = importlib.util.spec_from_file_location("hid_verifier", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestHidVerifier(unittest.TestCase):
    def test_keyboard_report_decode_and_validation(self) -> None:
        raw = bytes([0x02, 0x00, 0x04, 0x00, 0x00, 0x00, 0x00, 0x00])  # Shift+A
        rep = mod.parse_boot_keyboard_report(raw)
        self.assertEqual(rep["modifiers"], 0x02)
        self.assertEqual(rep["keys"], [0x04])
        with self.assertRaises(ValueError):
            mod.parse_boot_keyboard_report(b"\x00\x01")

    def test_abs_mouse_report_decode_and_verify(self) -> None:
        raw = struct.pack("<BHHb", 1, 16384, 32767, 0)
        rep = mod.parse_abs_mouse_report(raw)
        self.assertEqual(rep, {"buttons": 1, "x": 16384, "y": 32767, "wheel": 0})
        self.assertTrue(mod.verify_abs_mouse_packet(raw, expected_buttons=1, x=16384, y=32767))
        self.assertFalse(mod.verify_abs_mouse_packet(raw, expected_buttons=0, x=16384, y=32767))


if __name__ == "__main__":
    unittest.main()
