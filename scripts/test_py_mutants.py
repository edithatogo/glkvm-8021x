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


if __name__ == "__main__":
    unittest.main()
