import http.client
import http.server
import importlib.util
import json
import pathlib
import threading
import unittest

MOD_PATH = pathlib.Path(__file__).with_name("server.py")
spec = importlib.util.spec_from_file_location("kvm_sim_server", MOD_PATH)
if not spec or not spec.loader:
    raise RuntimeError(f"failed to load {MOD_PATH}")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _sim_secret() -> str:
    return "".join(["test", "-", "tok"])


class TestKvmSim(unittest.TestCase):
    def _serve(self, mode: str) -> tuple[http.server.ThreadingHTTPServer, int]:
        state = mod.SimState(mode, user="admin", password=_sim_secret())
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), mod._make_handler(state))
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        return srv, srv.server_address[1]

    def _req(
        self,
        port: int,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, bytes]:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            resp = conn.getresponse()
            return resp.status, resp.read()
        finally:
            conn.close()

    def test_all_six_modes_health_auth_and_snapshot(self) -> None:
        for mode in mod.VALID_MODES:
            with self.subTest(mode=mode):
                srv, port = self._serve(mode)
                try:
                    code, data = self._req(port, "GET", "/health")
                    self.assertEqual(code, 200)
                    self.assertEqual(json.loads(data)["mode"], mode)

                    if mode in ("pikvm", "glkvm", "blikvm"):
                        hdr = {"X-KVMD-User": "admin", "X-KVMD-Passwd": _sim_secret()}
                        code, _ = self._req(port, "GET", "/api/info")
                        self.assertEqual(code, 401)
                        code, _ = self._req(port, "GET", "/api/info", headers=hdr)
                        self.assertEqual(code, 200)
                        code, st_raw = self._req(port, "GET", "/api/streamer", headers=hdr)
                        self.assertEqual(code, 200)
                        self.assertTrue(json.loads(st_raw)["result"]["streamer"]["hdmi"]["signal"])
                        code, snap = self._req(port, "GET", "/api/streamer/snapshot", headers=hdr)
                        self.assertEqual(code, 200)
                        self.assertTrue(snap.startswith(b"\xff\xd8"))
                        code, _ = self._req(port, "GET", "/api/hid", headers=hdr)
                        self.assertEqual(code, 200)
                        code, _ = self._req(port, "GET", "/api/msd", headers=hdr)
                        self.assertEqual(code, 200)
                        code, _ = self._req(port, "POST", "/api/hid/print", body=b"hi", headers=hdr)
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port, "POST", "/api/hid/events/send_key?key=Enter", headers=hdr
                        )
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port, "POST", "/api/msd/set_params?image=x.iso", headers=hdr
                        )
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port, "POST", "/api/msd/set_connected?connected=true", headers=hdr
                        )
                        self.assertEqual(code, 200)
                        code, ev = self._req(port, "GET", "/_sim/events")
                        self.assertEqual(code, 200)
                        self.assertGreaterEqual(len(json.loads(ev)["events"]), 3)
                        code, _ = self._req(port, "GET", "/api/nope", headers=hdr)
                        self.assertEqual(code, 404)
                    elif mode == "tinypilot":
                        hdr = {"Authorization": f"Bearer {_sim_secret()}"}
                        code, _ = self._req(port, "GET", "/api/v1/status")
                        self.assertEqual(code, 401)
                        code, _ = self._req(port, "GET", "/api/v1/status", headers=hdr)
                        self.assertEqual(code, 200)
                        code, snap = self._req(port, "GET", "/api/v1/screenshot", headers=hdr)
                        self.assertEqual(code, 200)
                        self.assertTrue(snap.startswith(b"\xff\xd8"))
                        code, _ = self._req(
                            port,
                            "POST",
                            "/api/v1/paste",
                            body=b'{"text":"ok"}',
                            headers={**hdr, "Content-Type": "application/json"},
                        )
                        self.assertEqual(code, 200)
                    elif mode == "nanokvm":
                        code, _ = self._req(
                            port,
                            "POST",
                            "/api/auth/login",
                            body=b'{"username":"admin","password":"wrong"}',
                            headers={"Content-Type": "application/json"},
                        )
                        self.assertEqual(code, 401)
                        code, auth_raw = self._req(
                            port,
                            "POST",
                            "/api/auth/login",
                            body=json.dumps(
                                {"username": "admin", "password": _sim_secret()}
                            ).encode(),
                            headers={"Content-Type": "application/json"},
                        )
                        self.assertEqual(code, 200)
                        tok = json.loads(auth_raw)["data"]["token"]
                        hdr = {"Authorization": f"Bearer {tok}"}
                        code, _ = self._req(port, "GET", "/api/vm/info", headers=hdr)
                        self.assertEqual(code, 200)
                        code, snap = self._req(port, "GET", "/api/vm/screen", headers=hdr)
                        self.assertEqual(code, 200)
                        self.assertTrue(snap.startswith(b"\xff\xd8"))
                        code, _ = self._req(port, "GET", "/api/storage/image", headers=hdr)
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port, "POST", "/api/storage/image/mount", body=b"{}", headers=hdr
                        )
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port, "POST", "/api/storage/image/unmount", body=b"{}", headers=hdr
                        )
                        self.assertEqual(code, 200)
                    elif mode == "jetkvm":
                        hdr = {
                            "Authorization": f"Bearer {_sim_secret()}",
                            "Content-Type": "application/json",
                        }
                        code, rpc_raw = self._req(
                            port,
                            "POST",
                            "/jsonrpc",
                            body=json.dumps(
                                {"jsonrpc": "2.0", "id": 1, "method": "getDeviceStatus"}
                            ).encode(),
                            headers=hdr,
                        )
                        self.assertEqual(code, 200)
                        self.assertTrue(json.loads(rpc_raw)["result"]["online"])
                        code, _ = self._req(
                            port,
                            "POST",
                            "/jsonrpc",
                            body=b'{"jsonrpc":"2.0","id":2,"method":"listStorageImages"}',
                            headers=hdr,
                        )
                        self.assertEqual(code, 200)
                        code, _ = self._req(
                            port,
                            "POST",
                            "/jsonrpc",
                            body=b'{"jsonrpc":"2.0","id":3,"method":"sendKey"}',
                            headers=hdr,
                        )
                        self.assertEqual(code, 200)
                        code, _ = self._req(port, "GET", "/device/status", headers=hdr)
                        self.assertEqual(code, 200)
                        code, snap = self._req(port, "GET", "/snapshot", headers=hdr)
                        self.assertEqual(code, 200)
                        self.assertTrue(snap.startswith(b"\xff\xd8"))
                finally:
                    srv.shutdown()
                    srv.server_close()


if __name__ == "__main__":
    unittest.main()
