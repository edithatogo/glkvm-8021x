#!/usr/bin/env python3
"""Multi-KVM protocol simulator for Layer 1 container testing (stdlib only).

Modes: pikvm | glkvm | blikvm | jetkvm | nanokvm | tinypilot
"""

from __future__ import annotations

import argparse
import base64
import hmac
import http.server
import json
import os
import sys
import urllib.parse
from typing import Any

# Valid minimal 1x1 JPEG for deterministic, dependency-free snapshot responses.
MINIMAL_JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////"
    "////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA="
)

VALID_MODES = ("pikvm", "glkvm", "blikvm", "jetkvm", "nanokvm", "tinypilot")


class SimState:
    def __init__(self, mode: str, user: str = "admin", password: str = "") -> None:
        if mode not in VALID_MODES:
            raise ValueError(f"unsupported mode: {mode}")
        self.mode = mode
        self.user = user
        self.password = password
        self.token = f"sim-token-{mode}"
        self.caps_lock = False
        self.msd_connected = False
        self.msd_image = "rescue.iso"
        self.events: list[dict[str, Any]] = []

    def record(self, kind: str, payload: dict[str, Any]) -> None:
        self.events.append({"kind": kind, **payload})


def _make_handler(state: SimState) -> type[http.server.BaseHTTPRequestHandler]:
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _send_jpeg(self, data: bytes = MINIMAL_JPEG) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _read_body(self) -> bytes:
            length = int(self.headers.get("Content-Length", "0"))
            return self.rfile.read(length) if length > 0 else b""

        def _check_kvmd_auth(self) -> bool:
            user = self.headers.get("X-KVMD-User", "")
            passwd = self.headers.get("X-KVMD-Passwd", "")
            return hmac.compare_digest(user, state.user) and hmac.compare_digest(
                passwd, state.password
            )

        def _check_bearer(self) -> bool:
            auth = self.headers.get("Authorization", "")
            return hmac.compare_digest(auth, f"Bearer {state.password}") or hmac.compare_digest(
                auth, f"Bearer {state.token}"
            )

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            if path == "/health":
                self._send_json(200, {"ok": True, "mode": state.mode})
                return
            if path == "/_sim/events":
                self._send_json(200, {"ok": True, "events": state.events})
                return

            if state.mode in ("pikvm", "glkvm", "blikvm"):
                if not self._check_kvmd_auth():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                if path in ("/api/info", "/api/state"):
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "result": {
                                "system": {"model": state.mode},
                                "streamer": {
                                    "source": {"online": True, "resolution": {"w": 1280, "h": 720}}
                                },
                                "hid": {
                                    "online": True,
                                    "connected": True,
                                    "keyboard": {
                                        "online": True,
                                        "leds": {"caps": state.caps_lock},
                                    },
                                    "mouse": {"online": True, "absolute": True},
                                },
                            },
                        },
                    )
                    return
                if path == "/api/streamer":
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "result": {
                                "streamer": {
                                    "hdmi": {"signal": True, "real_resolution": "1280x720"},
                                    "source": {
                                        "online": True,
                                        "resolution": {"width": 1280, "height": 720},
                                    },
                                }
                            },
                        },
                    )
                    return
                if path == "/api/streamer/snapshot":
                    self._send_jpeg()
                    return
                if path == "/api/msd":
                    self._send_json(
                        200,
                        {
                            "ok": True,
                            "result": {
                                "storage": {"images": {state.msd_image: {"size": 1024}}},
                                "drive": {"connected": state.msd_connected},
                            },
                        },
                    )
                    return
                if path == "/api/hid":
                    self._send_json(
                        200,
                        {"ok": True, "result": {"keyboard": {"leds": {"caps": state.caps_lock}}}},
                    )
                    return

            elif state.mode == "tinypilot":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                if path == "/api/v1/status":
                    self._send_json(
                        200,
                        {
                            "online": True,
                            "hdmi_signal": True,
                            "resolution": "1280x720",
                            "caps_lock": state.caps_lock,
                        },
                    )
                    return
                if path == "/api/v1/screenshot":
                    self._send_jpeg()
                    return

            elif state.mode == "nanokvm":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                if path == "/api/vm/info":
                    self._send_json(
                        200,
                        {
                            "code": 0,
                            "data": {
                                "online": True,
                                "hdmi": True,
                                "resolution": "1280x720",
                                "capsLock": state.caps_lock,
                            },
                        },
                    )
                    return
                if path == "/api/vm/screen":
                    self._send_jpeg()
                    return
                if path == "/api/storage/image":
                    self._send_json(200, {"code": 0, "data": {"files": [state.msd_image]}})
                    return

            elif state.mode == "jetkvm":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                if path == "/device/status":
                    self._send_json(
                        200,
                        {
                            "online": True,
                            "hdmi_signal": True,
                            "resolution": "1280x720",
                            "hid_online": True,
                        },
                    )
                    return
                if path == "/snapshot":
                    self._send_jpeg()
                    return

            self._send_json(404, {"ok": False, "error": f"not found: {path}"})

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            raw = self._read_body()
            qs = urllib.parse.parse_qs(parsed.query)

            if state.mode == "nanokvm" and path == "/api/auth/login":
                body = json.loads(raw.decode("utf-8") or "{}")
                if hmac.compare_digest(
                    str(body.get("username", "")), state.user
                ) and hmac.compare_digest(str(body.get("password", "")), state.password):
                    self._send_json(200, {"code": 0, "data": {"token": state.token}})
                else:
                    self._send_json(401, {"code": 401, "msg": "invalid credentials"})
                return

            if state.mode in ("pikvm", "glkvm", "blikvm"):
                if not self._check_kvmd_auth():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                if path == "/api/hid/print":
                    state.record("paste", {"text": raw.decode("utf-8", "replace")})
                    self._send_json(200, {"ok": True, "result": {}})
                    return
                if path.startswith("/api/hid/events/"):
                    state.record("hid", {"path": path, "query": qs})
                    self._send_json(200, {"ok": True, "result": {}})
                    return
                if path == "/api/msd/set_connected":
                    state.msd_connected = qs.get("connected", ["false"])[0] == "true"
                    state.record("msd_connected", {"connected": state.msd_connected})
                    self._send_json(200, {"ok": True, "result": {}})
                    return
                if path == "/api/msd/set_params":
                    state.msd_image = qs.get("image", [state.msd_image])[0]
                    self._send_json(200, {"ok": True, "result": {}})
                    return

            elif state.mode == "tinypilot":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                payload = json.loads(raw.decode("utf-8") or "{}")
                state.record("tinypilot", {"path": path, "payload": payload})
                self._send_json(200, {"ok": True, "path": path})
                return

            elif state.mode == "nanokvm":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                payload = json.loads(raw.decode("utf-8") or "{}")
                state.record("nanokvm", {"path": path, "payload": payload})
                if path == "/api/storage/image/mount":
                    state.msd_connected = True
                elif path == "/api/storage/image/unmount":
                    state.msd_connected = False
                self._send_json(200, {"code": 0, "data": {}})
                return

            elif state.mode == "jetkvm":
                if not self._check_bearer():
                    self._send_json(401, {"ok": False, "error": "unauthorized"})
                    return
                req = json.loads(raw.decode("utf-8") or "{}")
                rpc_id = req.get("id", 1)
                method = str(req.get("method", ""))
                params = req.get("params", {})
                state.record("jetkvm_rpc", {"method": method, "params": params})
                if method == "getDeviceStatus":
                    result: Any = {
                        "online": True,
                        "hdmi_signal": True,
                        "resolution": "1280x720",
                        "hid_online": True,
                    }
                elif method == "listStorageImages":
                    result = {"images": [state.msd_image], "connected": state.msd_connected}
                else:
                    result = {"ok": True}
                self._send_json(200, {"jsonrpc": "2.0", "id": rpc_id, "result": result})
                return

            self._send_json(404, {"ok": False, "error": f"not found: {path}"})

    return Handler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Multi-KVM protocol simulator")
    parser.add_argument("--mode", choices=VALID_MODES, default=os.environ.get("KVM_MODE", "pikvm"))
    parser.add_argument("--host", default=os.environ.get("KVM_HOST", "0.0.0.0"))  # noqa: S104
    parser.add_argument("--port", type=int, default=int(os.environ.get("KVM_PORT", "8080")))
    parser.add_argument("--user", default=os.environ.get("KVM_USER", "admin"))
    parser.add_argument("--password", default=os.environ.get("KVM_PASS", "test-pass"))
    args = parser.parse_args(argv)

    state = SimState(args.mode, user=args.user, password=args.password)
    server = http.server.ThreadingHTTPServer((args.host, args.port), _make_handler(state))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
