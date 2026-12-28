import hashlib
import importlib.util
import pathlib
import tempfile
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("deterministic_tar.py")
spec = importlib.util.spec_from_file_location("deterministic_tar", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestDeterministicTar(unittest.TestCase):
    def test_two_builds_are_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            src = pathlib.Path(td) / "src"
            src.mkdir()
            (src / "ipkvm").write_bytes(b"binary-payload")
            out1 = pathlib.Path(td) / "a.tar.gz"
            out2 = pathlib.Path(td) / "b.tar.gz"
            mod.build_deterministic_tar_gz(src, ["ipkvm"], out1, mtime=1700000000)
            mod.build_deterministic_tar_gz(src, ["ipkvm"], out2, mtime=1700000000)
            h1 = hashlib.sha256(out1.read_bytes()).hexdigest()
            h2 = hashlib.sha256(out2.read_bytes()).hexdigest()
            self.assertEqual(h1, h2)

    def test_main_cli_builds_archive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            src = pathlib.Path(td) / "src"
            src.mkdir()
            (src / "ipkvm").write_bytes(b"cli-payload")
            out = pathlib.Path(td) / "cli.tar.gz"
            rc = mod.main(["--dir", str(src), "--out", str(out), "--mtime", "1700000000", "ipkvm"])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
