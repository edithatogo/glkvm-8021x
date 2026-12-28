import importlib.util
import json
import pathlib
import tempfile
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("generate_sbom.py")
spec = importlib.util.spec_from_file_location("generate_sbom", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestGenerateSbom(unittest.TestCase):
    def test_cyclonedx_sbom_is_sorted_and_deterministic(self) -> None:
        sample_lock = """
version = 4

[[package]]
name = "zeta"
version = "2.0.0"
checksum = "abcdef0123456789"

[[package]]
name = "alpha"
version = "1.0.0"
"""
        with tempfile.TemporaryDirectory() as td:
            lock = pathlib.Path(td) / "Cargo.lock"
            lock.write_text(sample_lock, encoding="utf-8")
            first = mod.build_cyclonedx_sbom(lock, root_name="ipkvm-rs", version="v1.0.0")
            second = mod.build_cyclonedx_sbom(lock, root_name="ipkvm-rs", version="v1.0.0")
            self.assertEqual(first, second)
            self.assertEqual(first["bomFormat"], "CycloneDX")
            self.assertEqual(first["specVersion"], "1.5")
            names = [c["name"] for c in first["components"]]
            self.assertEqual(names, ["alpha", "zeta"])
            self.assertEqual(first["components"][0]["purl"], "pkg:cargo/alpha@1.0.0")
            self.assertNotIn("hashes", first["components"][0])
            self.assertEqual(first["components"][1]["hashes"][0]["alg"], "SHA-256")
            self.assertEqual(len(first["dependencies"]), 2)
            self.assertEqual(first["dependencies"][0]["ref"], "alpha@1.0.0")

    def test_main_writes_real_repo_lock(self) -> None:
        repo_lock = pathlib.Path(__file__).resolve().parents[1] / "ipkvm" / "Cargo.lock"
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "sbom.cdx.json"
            rc = mod.main(
                [
                    "--lock",
                    str(repo_lock),
                    "--name",
                    "ipkvm-rs",
                    "--version",
                    "v1.0.0",
                    "--out",
                    str(out),
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertGreater(len(payload["components"]), 10)
            self.assertTrue(any(c["name"] == "ipkvm-rs" for c in payload["components"]))


if __name__ == "__main__":
    unittest.main()
