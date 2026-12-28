import importlib.util
import pathlib
import tempfile
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("verify_upstream_contracts.py")
spec = importlib.util.spec_from_file_location("verify_upstream_contracts", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _write_fixture(root: pathlib.Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class TestVerifyUpstreamContracts(unittest.TestCase):
    def test_all_five_platforms_pass_with_valid_fixtures(self) -> None:
        fixtures: dict[str, dict[str, str]] = {
            "pikvm": {
                "kvmd/apps/kvmd/api/streamer.py": (
                    '@exposed_http("GET", "/streamer")\n'
                    "def s(): pass\n# /streamer/snapshot /streamer/ocr\n"
                ),
                "kvmd/apps/kvmd/api/hid.py": (
                    "# /hid /hid/print /hid/events/send_key "
                    "/hid/events/send_shortcut /hid/events/send_mouse_button\n"
                ),
                "kvmd/apps/kvmd/api/atx.py": "x = 1\n",
                "kvmd/apps/kvmd/api/msd.py": "x = 1\n",
                "kvmd/apps/kvmd/api/auth.py": "x = 1\n",
            },
            "jetkvm": {
                "go.mod": "module github.com/jetkvm/kvm\n",
                "api_http.go": 'gin.H{"jsonrpc": "2.0"}\n',
                "api_mcp.go": "package kvm\n",
                "api_stream.go": "package kvm\n",
                "api_access_test.go": "package kvm\n",
            },
            "nanokvm": {
                "server/go.mod": "module NanoKVM-Server\n",
                "server/router/vm.go": '"/vm/info" "/vm/gpio" "/vm/screen"\n',
                "server/router/hid.go": '"/hid/paste" "/hid/leds"\n',
                "server/router/storage.go": (
                    '"/storage/media" "/storage/media/mount" "/storage/media/eject"\n'
                ),
            },
            "tinypilot": {
                "app/api.py": (
                    "# @api_blueprint.route('/auth'\n"
                    "# @api_blueprint.route('/shutdown'\n"
                    "# @api_blueprint.route('/restart'\n"
                ),
                "app/js_to_hid.py": "x = 1\n",
                "app/atomic_file.py": "x = 1\n",
            },
            "blikvm": {
                "package.json": '{"name": "blikvm-server"}\n',
                "src/server/server.js": "app.post('/api/login'); app.get('/api/auth/state');\n",
                "src/server/keyboard.js": "",
                "src/server/mouse.js": "",
                "src/server/kvmd_event_listenner.js": "",
            },
        }
        for platform, files in fixtures.items():
            with tempfile.TemporaryDirectory() as td:
                root = pathlib.Path(td)
                _write_fixture(root, files)
                self.assertEqual(mod.verify_platform(platform, root), [], msg=platform)
                self.assertEqual(mod.main([platform, str(root)]), 0)

    def test_missing_file_and_missing_marker_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            _write_fixture(root, {"go.mod": "module wrong\n"})
            errors = mod.verify_platform("jetkvm", root)
            self.assertTrue(any("missing expected marker" in e for e in errors))
            self.assertTrue(any("missing required file: api_http.go" in e for e in errors))
            self.assertEqual(mod.main(["jetkvm", str(root)]), 1)

    def test_python_syntax_error_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            _write_fixture(
                root,
                {
                    "app/api.py": (
                        "def broken(:\n"
                        "@api_blueprint.route('/auth'\n"
                        "@api_blueprint.route('/shutdown'\n"
                        "@api_blueprint.route('/restart'\n"
                    ),
                    "app/js_to_hid.py": "x = 1\n",
                    "app/atomic_file.py": "x = 1\n",
                },
            )
            errors = mod.verify_platform("tinypilot", root)
            self.assertTrue(any("python syntax error" in e for e in errors))

    def test_invalid_platform_and_cli_arity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            errors = mod.verify_platform("unknownkvm", pathlib.Path(td))
            self.assertTrue(any("unknown platform" in e for e in errors))
        self.assertEqual(mod.main(["only-one-arg"]), 2)


if __name__ == "__main__":
    unittest.main()
