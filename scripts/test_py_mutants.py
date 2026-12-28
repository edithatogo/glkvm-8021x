import importlib.util
import pathlib
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("py_mutants.py")
spec = importlib.util.spec_from_file_location("py_mutants", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestPyMutants(unittest.TestCase):
    def test_finds_compare_sites_in_ast(self) -> None:
        import ast

        tree = ast.parse("def f(a, b):\n    return a == b or a < b\n")
        self.assertEqual(len(mod.find_compare_sites(tree)), 2)

    def test_run_mutations_and_main_on_tiny_module(self) -> None:
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            tdir = root / "pkg"
            tdir.mkdir()
            (tdir / "calc.py").write_text("def is_pos(x):\n    return x > 0\n", encoding="utf-8")
            (tdir / "test_calc.py").write_text(
                "import unittest\nfrom pkg import calc\n"
                "class T(unittest.TestCase):\n"
                "    def test_pos(self):\n"
                "        self.assertFalse(calc.is_pos(0))\n"
                "        self.assertTrue(calc.is_pos(1))\n",
                encoding="utf-8",
            )
            old_cwd = pathlib.Path.cwd()
            try:
                os.chdir(root)
                rc = mod.main(
                    [
                        "--target",
                        "pkg/calc.py",
                        "--test-dir",
                        "pkg",
                        "--max-mutants",
                        "5",
                        "--min-kill-pct",
                        "100",
                    ]
                )
            finally:
                os.chdir(old_cwd)
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
