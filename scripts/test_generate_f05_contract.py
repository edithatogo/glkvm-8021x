import importlib.util
import json
import pathlib
import tempfile
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("generate_f05_contract.py")
spec = importlib.util.spec_from_file_location("generate_f05_contract", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestGenerateF05Contract(unittest.TestCase):
    def test_contract_is_sorted_and_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            a = pathlib.Path(td) / "b.tar.gz"
            b = pathlib.Path(td) / "a.cdx.json"
            a.write_bytes(b"tarball")
            b.write_bytes(b"sbom")
            c1 = mod.build_f05_contract(tag="v1.0.0", commit="abc123", artifacts=[a, b])
            c2 = mod.build_f05_contract(tag="v1.0.0", commit="abc123", artifacts=[b, a])
            self.assertEqual(c1, c2)
            self.assertEqual(c1["schema_version"], 1)
            self.assertEqual([x["name"] for x in c1["artifacts"]], ["a.cdx.json", "b.tar.gz"])

    def test_main_writes_contract_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            art = pathlib.Path(td) / "ipkvm.tar.gz"
            art.write_bytes(b"payload")
            out = pathlib.Path(td) / "f05.json"
            rc = mod.main(["--tag", "v1.0.0", "--commit", "deadbeef", "--out", str(out), str(art)])
            self.assertEqual(rc, 0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["tag"], "v1.0.0")
            self.assertEqual(payload["commit"], "deadbeef")
            self.assertEqual(len(payload["artifacts"][0]["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
