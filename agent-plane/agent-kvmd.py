#!/usr/bin/env python3
"""Pure frame-diff, perceptual-hash, coordinate scaling, and agent-kvmd HTTP/Unix daemon."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import hashlib
import hmac
import http.client
import importlib
import io
import ipaddress
import json
import os
import signal
import socket
import stat
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

# Pure helpers (safe to import without aiohttp/Pillow for lightweight unit tests).

ALLOWED_MOUSE_BUTTONS = frozenset({"left", "right", "middle"})
ALLOWED_ATX_ACTIONS = frozenset({"status", "power-short", "power-long", "reset"})
ALLOWED_EDID_PRESETS = frozenset({"1080p60", "1080p30", "720p60", "4k30", "headless_1080p"})
_BUNDLE_REDACTED_KEYS = frozenset({"password", "token", "text", "keystrokes", "authorization"})
RING_BUFFER_MAX_BYTES = 2 * 1024 * 1024  # 2 MiB hard cap for RV1126BP RAM budget.


def should_invoke_vlm(
    diff_pct: float,
    age_ms: float,
    *,
    diff_threshold: float = 1.0,
    max_stale_ms: float = 15000.0,
    dhash: str = "",
) -> dict[str, Any]:
    """Suppress redundant VLM calls on static screens unless max_stale_ms expires."""
    if diff_pct >= diff_threshold:
        reason = "visual_delta"
        invoke = True
    elif age_ms >= max_stale_ms:
        reason = "stale_timeout"
        invoke = True
    else:
        reason = "static_suppressed"
        invoke = False
    return {
        "invoke_vlm": invoke,
        "reason": reason,
        "diff_pct": round(float(diff_pct), 3),
        "dhash": dhash,
    }


def build_action_receipt(
    *,
    ok: bool,
    pre_hash: str | None,
    post_hash: str | None,
    diff_pct: float,
    signal_state: str,
    capture_gen: int,
    retries: int = 0,
) -> dict[str, Any]:
    """Build compact verification receipt returned on mutating HID/ATX calls."""
    return {
        "ok": bool(ok),
        "pre_hash": pre_hash,
        "post_hash": post_hash,
        "diff_pct": round(float(diff_pct), 3),
        "signal_state": signal_state,
        "capture_gen": int(capture_gen),
        "retries": int(retries),
    }


class FailureRingBuffer:
    """Fixed-size <= 2 MiB in-memory ring buffer with automatic secret/keystroke redaction."""

    def __init__(self, max_bytes: int = RING_BUFFER_MAX_BYTES) -> None:
        self.max_bytes = max(0, min(int(max_bytes), RING_BUFFER_MAX_BYTES))
        self._items: list[tuple[int, dict[str, Any]]] = []
        self._used_bytes = 0

    @classmethod
    def _redact(cls, obj: Any) -> Any:
        if isinstance(obj, dict):
            return {
                k: ("<redacted>" if str(k).lower() in _BUNDLE_REDACTED_KEYS else cls._redact(v))
                for k, v in obj.items()
            }
        if isinstance(obj, list):
            return [cls._redact(v) for v in obj]
        return obj

    def push(self, event: dict[str, Any]) -> None:
        safe = self._redact(event)
        size = len(json.dumps(safe, separators=(",", ":")).encode("utf-8"))
        if size > self.max_bytes:
            return
        while self._items and self._used_bytes + size > self.max_bytes:
            old_size, _ = self._items.pop(0)
            self._used_bytes -= old_size
        self._items.append((size, safe))
        self._used_bytes += size

    def snapshot(self) -> dict[str, Any]:
        return {
            "byte_size": self._used_bytes,
            "max_bytes": self.max_bytes,
            "count": len(self._items),
            "events": [item for _, item in self._items],
        }


def validate_edid_preset(preset: str) -> str:
    clean = preset.strip().lower()
    if clean not in ALLOWED_EDID_PRESETS:
        raise ValueError(f"unsupported EDID preset: {preset!r}")
    return clean


def route_fast_path(
    screen_text: str,
    signal_state: str,
    serial_tail: str = "",
) -> str:
    """Route text-heavy/BIOS/GRUB/TTY/panic screens to serial or OCR before VLM fallback."""
    if serial_tail.strip():
        return "serial"
    low = screen_text.lower()
    if any(
        tok in low
        for tok in ("kernel panic", "gnu grub", "uefi", "bios", "login:", "tty", "systemctl")
    ):
        return "ocr"
    if signal_state in ("no-cable", "no-signal", "unsupported-mode"):
        return "signal_only"
    return "vlm"


CAPABILITY_TIER_ORDER: dict[str, int] = {
    "observe": 1,
    "read": 1,
    "operate": 2,
    "input": 2,
    "interrupt": 3,
    "mutate": 4,
    "destroy": 5,
    "power": 5,
}
GENESIS_HASH = "0" * 64


def classify_signal_state(
    hdmi_signal: bool | None,
    resolution: str | None = None,
    cable_present: bool | None = None,
    unsupported_mode: bool | None = None,
) -> str:
    """Distinguish no-cable, no-signal, unsupported-mode, active-signal, and unknown."""
    if cable_present is False:
        return "no-cable"
    if unsupported_mode is True:
        return "unsupported-mode"
    if hdmi_signal is True:
        return "active-signal"
    if hdmi_signal is False:
        return "no-signal"
    if resolution and resolution not in ("0x0", "unknown"):
        return "active-signal"
    return "unknown"


def check_capability_tier(granted: str, required: str) -> None:
    """Enforce 5-tier policy hierarchy (backward-compatible with legacy read/input/power)."""
    g = CAPABILITY_TIER_ORDER.get(granted.lower())
    r = CAPABILITY_TIER_ORDER.get(required.lower())
    if g is None or r is None:
        raise ValueError(f"unknown capability tier: granted={granted!r} required={required!r}")
    if g < r:
        raise PermissionError(f"capability '{granted}' cannot satisfy required tier '{required}'")


def validate_msd_mount(image: str, force: bool, allowlist_dir: Path | None = None) -> Path:
    """Gate MSD ISO mounting behind --force and an explicit allowlist directory."""
    if not force:
        raise PermissionError("msd mount requires force=true / --force")
    if not image or "\x00" in image:
        raise ValueError("invalid msd image path")
    root = allowlist_dir or Path("/var/lib/kvmd/msd")
    root_str = os.path.realpath(str(root))
    raw_root_str = os.path.normpath(str(root))
    norm = os.path.normpath(image)
    if norm.startswith(root_str + os.sep):
        rel = os.path.relpath(norm, root_str)
    elif norm.startswith(raw_root_str + os.sep):
        rel = os.path.relpath(norm, raw_root_str)
    elif not Path(image).is_absolute():
        rel = norm
    else:
        raise ValueError(f"msd image must reside under allowlist {root_str}")
    joined = os.path.normpath(os.path.join(root_str, rel))  # noqa: PTH118 - string-only sandbox check
    if not joined.startswith(root_str + os.sep):
        raise ValueError(f"msd image escapes allowlist {root_str}")
    resolved = os.path.realpath(joined)
    if not resolved.startswith(root_str + os.sep):
        raise ValueError(f"msd image escapes allowlist {root_str}")
    return Path(resolved)


def validate_magic_hotkey(keys: list[str], force: bool) -> list[str]:
    """Require force=true for SysRq chords so agents cannot accidentally trigger kernel panic."""
    cleaned = [str(k).strip() for k in keys if str(k).strip()]
    if not cleaned:
        raise ValueError("keys required")
    if any("sysrq" in k.lower() for k in cleaned) and not force:
        raise PermissionError("SysRq magic hotkey requires force=true / --force")
    return cleaned


def check_coordinate_gen(expected_gen: int | None, current_gen: int) -> None:
    """Reject stale absolute clicks when capture resolution/generation has drifted."""
    if expected_gen is not None and int(expected_gen) != int(current_gen):
        raise RuntimeError(
            f"coordinate_drift: expected_gen={expected_gen} current_gen={current_gen}"
        )


def compute_audit_hash(prev_hash: str, entry: dict[str, Any]) -> str:
    canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(f"{prev_hash}\n{canonical}".encode()).hexdigest()


def append_chained_audit(path: Path, entry: dict[str, Any]) -> dict[str, Any]:
    """Append a metadata-only SHA-256 hash-chained JSONL audit entry (chmod 0600)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    prev_hash = GENESIS_HASH
    if path.exists():
        for line in reversed(path.read_text(encoding="utf-8").splitlines()):
            if not line.strip():
                continue
            try:
                prev_hash = str(json.loads(line).get("entry_hash", GENESIS_HASH))
                break
            except (json.JSONDecodeError, ValueError):
                prev_hash = GENESIS_HASH
    payload = {k: v for k, v in entry.items() if k != "entry_hash"}
    payload["prev_hash"] = prev_hash
    payload["entry_hash"] = compute_audit_hash(prev_hash, payload)
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
    return payload


def verify_chained_audit(path: Path) -> bool:
    if not path.exists():
        return True
    expected_prev = GENESIS_HASH
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        prev = obj.get("prev_hash")
        recorded = obj.get("entry_hash")
        if prev != expected_prev or not recorded:
            return False
        payload = {k: v for k, v in obj.items() if k != "entry_hash"}
        if compute_audit_hash(prev, payload) != recorded:
            return False
        expected_prev = recorded
    return True


def read_mode_fast(state_dir: Path) -> str:
    """Read current KVM mode directly from state dir without spawning kvm-mode-ctl."""
    try:
        raw = (state_dir / "mode").read_text(encoding="utf-8").strip()
    except OSError:
        return "human"
    return raw or "human"


def write_bytes_nofollow(path: Path, data: bytes) -> None:
    """Write bytes without following symlinks and with owner-only mode 0600."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)


def validate_bind_address(bind: str) -> tuple[str, int]:
    """Overlay-agnostic bind check: loopback/private/CGNAT/ULA/link-local IP literals only.

    Covers Tailscale, Headscale, NetBird (100.64.0.0/10), ZeroTier and LAN ranges; refuses
    wildcard and public addresses so the control plane is never exposed to the internet.
    """
    host, sep, port_str = bind.rpartition(":")
    if not sep or not host or not port_str.isdigit():
        raise ValueError("bind must be IP:PORT")
    port = int(port_str)
    if not 1 <= port <= 65535:
        raise ValueError("bind port out of range")
    try:
        ip = ipaddress.ip_address(host.strip("[]"))
    except ValueError as exc:
        raise ValueError("bind host must be an IP literal") from exc
    cgnat = ipaddress.ip_network("100.64.0.0/10")
    if ip.is_unspecified or not (
        ip.is_loopback or ip.is_private or ip.is_link_local or (ip.version == 4 and ip in cgnat)
    ):
        raise ValueError("bind must be a loopback/private/overlay address, not wildcard or public")
    return str(ip), port


def validate_out_path(raw: str, allowed_root: Path | None = None) -> Path:
    if "\x00" in raw:
        raise ValueError("invalid NUL byte in path")
    root_str = os.path.realpath(str(allowed_root or Path("/tmp")))  # noqa: S108
    raw_root_str = os.path.normpath(str(allowed_root or Path("/tmp")))  # noqa: S108
    # Normalize purely as a string first so untrusted input never hits realpath outside root.
    norm = os.path.normpath(raw)
    if norm.startswith(root_str + os.sep):
        rel = os.path.relpath(norm, root_str)
    elif norm.startswith(raw_root_str + os.sep):
        rel = os.path.relpath(norm, raw_root_str)
    else:
        raise ValueError(f"out path must reside under {root_str}")
    joined = os.path.normpath(os.path.join(root_str, rel))  # noqa: PTH118 - string-only sandbox check
    if not joined.startswith(root_str + os.sep):
        raise ValueError(f"out path must reside under {root_str}")
    resolved = os.path.realpath(joined)
    if not resolved.startswith(root_str + os.sep):
        raise ValueError(f"out path must reside under {root_str}")
    return Path(resolved)


def verify_bearer_token(auth_header: str, expected_token: str | None) -> bool:
    if not expected_token:
        return False
    return hmac.compare_digest(auth_header, f"Bearer {expected_token}")


def encode_kvmd_query(value: str) -> str:
    return urllib.parse.quote(value, safe="")


def validate_mouse_button(btn: str) -> str:
    if btn not in ALLOWED_MOUSE_BUTTONS:
        raise ValueError(f"invalid mouse button: {btn}")
    return btn


def validate_atx_action(action: str) -> str:
    if action not in ALLOWED_ATX_ACTIONS:
        raise ValueError(f"invalid atx action: {action}")
    return action


def scale_coords(x: float, y: float, width: int, height: int) -> tuple[int, int]:
    """Scale normalized (0.0..1.0) or pixel coordinates to kvmd absolute HID (-32768..32767)."""
    if 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0:
        rx, ry = x, y
    else:
        if width <= 0 or height <= 0:
            raise ValueError("screen dimensions must be positive for pixel coordinates")
        rx = max(0.0, min(1.0, x / float(width)))
        ry = max(0.0, min(1.0, y / float(height)))
    hx = max(-32768, min(32767, round(rx * 65535.0 - 32768.0)))
    hy = max(-32768, min(32767, round(ry * 65535.0 - 32768.0)))
    return hx, hy


def parse_crop(spec: str | None) -> tuple[float, float, float, float] | None:
    if not spec:
        return None
    parts = [float(p.strip()) for p in spec.split(",")]
    if len(parts) != 4:
        raise ValueError("crop must be rx,ry,rw,rh")
    rx, ry, rw, rh = parts
    if not (0.0 <= rx <= 1.0 and 0.0 <= ry <= 1.0 and rw > 0.0 and rh > 0.0):
        raise ValueError("crop values out of range")
    return rx, ry, rw, rh


def check_atx_force(action: str, force: bool) -> None:
    if action in ("power-long", "reset") and not force:
        raise PermissionError(f"atx action '{action}' requires force=true / --force")


def compute_dhash_from_luma(pixels_9x8: list[int]) -> str:
    """Compute 64-bit difference hash (16 hex chars) from 9x8 row-major grayscale values."""
    if len(pixels_9x8) != 72:
        raise ValueError("expected 72 grayscale pixels (9x8)")
    bits = 0
    for row in range(8):
        base = row * 9
        for col in range(8):
            bits = (bits << 1) | (1 if pixels_9x8[base + col] > pixels_9x8[base + col + 1] else 0)
    return f"{bits:016x}"


def compute_diff_and_rect_from_luma(
    a: list[int], b: list[int], width: int, height: int, threshold: int = 12
) -> tuple[float, dict[str, float] | None]:
    """Return (diff_pct, normalized_dirty_rect_or_None) for two equal-sized grayscale buffers."""
    if len(a) != len(b) or width <= 0 or height <= 0:
        raise ValueError("invalid frame buffers")
    if a == b:
        return 0.0, None
    total = len(a)
    changed = 0
    min_x, min_y = width, height
    max_x, max_y = -1, -1
    # Row-wise scan: skip identical rows with one C-level compare, avoid per-pixel divmod/abs.
    for y, start in enumerate(range(0, total, width)):
        ra = a[start : start + width]
        rb = b[start : start + width]
        if ra == rb:
            continue
        xs = [
            x
            for x, (p, q) in enumerate(zip(ra, rb, strict=True))
            if p - q > threshold or q - p > threshold
        ]
        if xs:
            changed += len(xs)
            min_x = min(min_x, xs[0])
            max_x = max(max_x, xs[-1])
            min_y = min(min_y, y)
            max_y = y
    pct = (changed / float(total)) * 100.0 if total else 0.0
    if changed == 0 or max_x < min_x or max_y < min_y:
        return pct, None
    rect = {
        "rx": round(min_x / width, 4),
        "ry": round(min_y / height, 4),
        "rw": round((max_x - min_x + 1) / width, 4),
        "rh": round((max_y - min_y + 1) / height, 4),
    }
    return pct, rect


class _UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, socket_path: str, timeout: float = 10.0) -> None:
        super().__init__("localhost", timeout=timeout)
        self.socket_path = socket_path

    def connect(self) -> None:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        try:
            sock.connect(self.socket_path)
        except Exception:
            sock.close()
            raise
        self.sock = sock


def unix_http_request(
    socket_path: str,
    method: str,
    path: str,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 10.0,
) -> tuple[int, bytes]:
    conn = _UnixHTTPConnection(socket_path, timeout=timeout)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        resp = conn.getresponse()
        return resp.status, resp.read()
    finally:
        conn.close()


def _create_app(args: argparse.Namespace) -> Any:
    web: Any = importlib.import_module("aiohttp.web")
    Image: Any = importlib.import_module("PIL.Image")

    state: dict[str, Any] = {
        "last_frame": None,
        "last_size": (1920, 1080),
        "last_dhash": None,
        "last_vlm_ts_ms": 0.0,
        "capture_gen": 1,
        "lease_epoch": 0,
        "token": None,
    }
    ring = FailureRingBuffer()

    if args.token_file and Path(args.token_file).exists():
        state["token"] = Path(args.token_file).read_text(encoding="utf-8").strip()

    def _kvmd_headers(ctype: str | None = None) -> dict[str, str]:
        hdrs: dict[str, str] = {}
        if ctype:
            hdrs["Content-Type"] = ctype
        user = os.environ.get("AGENT_KVMD_USER", "")
        passwd = os.environ.get("AGENT_KVMD_PASS", "")
        if user and passwd:
            hdrs["X-KVMD-User"] = user
            hdrs["X-KVMD-Passwd"] = passwd
        return hdrs

    def _capture_jpeg() -> bytes:
        # 1. Try kvmd Unix socket first (sub-100ms on GL-RM1V2; avoids ustreamer-dump hang).
        kvmd_err: str | None = None
        try:
            code, data = unix_http_request(
                args.kvmd_sock,
                "GET",
                "/streamer/snapshot?allow_offline=1",
                headers=_kvmd_headers(),
                timeout=10.0,
            )
            if code == 200 and data.startswith(b"\xff\xd8"):
                return data
            kvmd_err = f"kvmd HTTP {code}"
        except OSError as exc:
            kvmd_err = str(exc)
        # 2. Fall back to ustreamer Unix socket (no auth required locally).
        try:
            code, data = unix_http_request(args.ustreamer_sock, "GET", "/snapshot", timeout=5.0)
            if code == 200 and data.startswith(b"\xff\xd8"):
                return data
        except OSError:
            pass
        # 3. Opt-in shared memory sink dump (disabled by default: hangs >3s on GL-RM1V2).
        if (
            os.environ.get("AGENT_KVMD_USE_SHM_DUMP") == "1"
            and Path("/usr/bin/ustreamer-dump").exists()
            and Path("/dev/shm/kvmd::ustreamer::jpeg").exists()  # noqa: S108
        ):
            try:
                proc = subprocess.run(
                    check=False,
                    args=[
                        "/usr/bin/ustreamer-dump",
                        "--sink",
                        "kvmd::ustreamer::jpeg",
                        "--count",
                        "1",
                        "--sink-timeout",
                        "1",
                        "--output",
                        "-",
                    ],
                    capture_output=True,
                    timeout=3,
                )
                if proc.returncode == 0 and proc.stdout.startswith(b"\xff\xd8"):
                    return proc.stdout
            except (subprocess.TimeoutExpired, OSError):
                pass
        raise RuntimeError(f"streamer_idle_or_unavailable ({kvmd_err})")

    def _analyze_frame(
        raw: bytes, crop: tuple[float, float, float, float] | None
    ) -> dict[str, Any]:
        img = Image.open(io.BytesIO(raw)).convert("L")
        w, h = img.size
        if (w, h) != state["last_size"]:
            state["capture_gen"] = int(state["capture_gen"]) + 1
        state["last_size"] = (w, h)
        if crop:
            rx, ry, rw, rh = crop
            box = (
                max(0, round(rx * w)),
                max(0, round(ry * h)),
                min(w, round((rx + rw) * w)),
                min(h, round((ry + rh) * h)),
            )
            img = img.crop(box)

        def _luma_pixels(im: Any, size: tuple[int, int]) -> list[int]:
            resized = im.resize(size)
            getter = getattr(resized, "get_flattened_data", resized.getdata)
            return list(getter())

        dhash = compute_dhash_from_luma(_luma_pixels(img, (9, 8)))
        tw, th = 160, 90
        cur_luma = _luma_pixels(img, (tw, th))
        diff_pct = 0.0
        dirty_rect = None
        prev_raw = state.get("last_frame")
        if prev_raw is not None:
            pimg = Image.open(io.BytesIO(prev_raw)).convert("L")
            if crop:
                pw, ph = pimg.size
                rx, ry, rw, rh = crop
                pimg = pimg.crop(
                    (
                        max(0, round(rx * pw)),
                        max(0, round(ry * ph)),
                        min(pw, round((rx + rw) * pw)),
                        min(ph, round((ry + rh) * ph)),
                    )
                )
            prev_luma = _luma_pixels(pimg, (tw, th))
            diff_pct, dirty_rect = compute_diff_and_rect_from_luma(prev_luma, cur_luma, tw, th)
        state["last_frame"] = raw
        state["last_dhash"] = dhash
        return {
            "width": w,
            "height": h,
            "capture_gen": state["capture_gen"],
            "dhash": dhash,
            "diff_pct": round(diff_pct, 3),
            "dirty_rect": dirty_rect,
            "bytes": len(raw),
        }

    def _run_mode_ctl(*ctl_args: str) -> dict[str, Any]:
        proc = subprocess.run(  # noqa: S603
            ["/bin/sh", args.mode_ctl, *ctl_args, "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "kvm-mode-ctl failed")
        return json.loads(proc.stdout.strip())

    def _hid_caps_lock() -> bool | None:
        code, data = unix_http_request(
            args.kvmd_sock, "GET", "/hid", headers=_kvmd_headers(), timeout=5.0
        )
        if code != 200:
            return None
        try:
            payload = json.loads(data)
            return payload.get("result", {}).get("keyboard", {}).get("leds", {}).get("caps")
        except (OSError, ValueError, AttributeError):
            return None

    def _kvmd_post(
        path: str, body: bytes | None = None, ctype: str | None = None
    ) -> tuple[int, bytes]:
        return unix_http_request(
            args.kvmd_sock, "POST", path, body=body, headers=_kvmd_headers(ctype), timeout=15.0
        )

    def _wait_stable(
        timeout_ms: int, threshold: float, crop: tuple[float, float, float, float] | None
    ) -> dict[str, Any]:
        deadline = time.monotonic() + (timeout_ms / 1000.0)
        baseline = _capture_jpeg()
        _analyze_frame(baseline, crop)
        changed = False
        settled = False
        stable_ticks = 0
        max_diff = 0.0
        start = time.monotonic()
        while time.monotonic() < deadline:
            time.sleep(0.25)
            raw = _capture_jpeg()
            info = _analyze_frame(raw, crop)
            max_diff = max(max_diff, info["diff_pct"])
            if info["diff_pct"] >= threshold:
                changed = True
                stable_ticks = 0
            elif changed:
                stable_ticks += 1
                if stable_ticks >= 2:
                    settled = True
                    break
        return {
            "changed": changed,
            "settled": settled,
            "max_diff_pct": round(max_diff, 3),
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "dhash": state["last_dhash"],
        }

    def _check_auth(request: Any) -> bool:
        # Unix socket requests are gated by filesystem mode (0660); TCP requires Bearer token.
        transport = request.transport
        if transport is None:
            return False
        sock = transport.get_extra_info("socket")
        if sock is not None and sock.family == socket.AF_UNIX:
            return True
        token = state.get("token")
        auth = request.headers.get("Authorization", "")
        return verify_bearer_token(auth, token)

    @web.middleware
    async def auth_mw(request: Any, handler: Any) -> Any:
        if request.path == "/health":
            return await handler(request)
        if not _check_auth(request):
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        return await handler(request)

    async def _wake_and_capture() -> bytes:
        aiohttp: Any = importlib.import_module("aiohttp")
        timeout = aiohttp.ClientTimeout(total=4.0)
        connector = aiohttp.UnixConnector(path=args.kvmd_sock)
        last_err: RuntimeError | None = None
        try:
            async with (
                aiohttp.ClientSession(connector=connector, timeout=timeout) as session,
                session.ws_connect(
                    "http://localhost/ws?stream=1",
                    headers=_kvmd_headers(),
                    heartbeat=1.0,
                ) as ws,
            ):
                for _ in range(6):
                    await asyncio.sleep(0.25)
                    try:
                        raw = await asyncio.to_thread(_capture_jpeg)
                        await ws.close()
                        return raw
                    except RuntimeError as exc:
                        last_err = exc
                await ws.close()
        except Exception as exc:  # noqa: BLE001 - aiohttp/ws errors vary; fall back to snapshot
            # Mock or older kvmd may close/reject /ws before upgrading; still retry snapshot once.
            if last_err is None:
                last_err = RuntimeError(str(exc))
        try:
            return await asyncio.to_thread(_capture_jpeg)
        except RuntimeError as exc:
            raise exc if last_err is None else RuntimeError(str(exc)) from exc

    async def handle_health(_request: Any) -> Any:
        state_dir = Path(getattr(args, "state_dir", "/run/agent-kvm"))
        mode = read_mode_fast(state_dir)
        return web.json_response({"ok": True, "service": "agent-kvmd", "mode": mode})

    async def handle_mode_get(_request: Any) -> Any:
        return web.json_response(
            {"ok": True, "result": await asyncio.to_thread(_run_mode_ctl, "status")}
        )

    async def handle_mode_post(request: Any) -> Any:
        body = await request.json()
        mode = str(body.get("mode", "status"))
        if mode not in ("human", "hybrid", "agent", "status"):
            return web.json_response({"ok": False, "error": f"invalid mode: {mode}"}, status=400)
        ctl = [mode]
        if mode == "agent" and body.get("ttl"):
            ctl.extend(["--ttl", str(int(body["ttl"]))])
        return web.json_response(
            {"ok": True, "result": await asyncio.to_thread(_run_mode_ctl, *ctl)}
        )

    async def handle_heartbeat(_request: Any) -> Any:
        return web.json_response(
            {"ok": True, "result": await asyncio.to_thread(_run_mode_ctl, "heartbeat")}
        )

    async def handle_screen(request: Any) -> Any:
        crop = parse_crop(request.query.get("crop"))
        wake = request.query.get("wake", "").lower() in ("1", "true", "yes")
        out_raw = request.query.get("out")
        out_path: Path | None = None
        if out_raw:
            try:
                out_path = validate_out_path(out_raw)
            except ValueError as exc:
                return web.json_response({"ok": False, "error": str(exc)}, status=400)
        try:
            raw = await asyncio.to_thread(_capture_jpeg)
        except RuntimeError as exc:
            if not wake:
                return web.json_response({"ok": False, "error": str(exc)}, status=503)
            try:
                raw = await _wake_and_capture()
            except RuntimeError as retry_exc:
                return web.json_response({"ok": False, "error": str(retry_exc)}, status=503)
        info = await asyncio.to_thread(_analyze_frame, raw, crop)
        if out_path is not None:
            await asyncio.to_thread(write_bytes_nofollow, out_path, raw)
            info["out"] = str(out_path)
        return web.json_response({"ok": True, "result": info})

    async def handle_wait_stable(request: Any) -> Any:
        body = await request.json() if request.can_read_body else {}
        timeout_ms = int(body.get("timeout_ms", 3000))
        threshold = float(body.get("threshold", 1.0))
        crop = parse_crop(body.get("crop"))
        res = await asyncio.to_thread(_wait_stable, timeout_ms, threshold, crop)
        return web.json_response({"ok": True, "result": res})

    def _release_all_hid() -> None:
        with contextlib.suppress(OSError):
            _kvmd_post("/hid/reset")

    def _audit(action: str, ok: bool, detail: str = "") -> None:
        entry: dict[str, Any] = {
            "ts_epoch_ms": int(time.time() * 1000),
            "action": action,
            "ok": ok,
            "lease_epoch": state["lease_epoch"],
        }
        if detail:
            entry["detail"] = detail
        ring.push(entry)
        audit_file = getattr(args, "audit_file", "")
        if not audit_file:
            return
        with contextlib.suppress(OSError):
            append_chained_audit(Path(audit_file), entry)

    async def handle_bundle_latest(_request: Any) -> Any:
        return web.json_response({"ok": True, "result": ring.snapshot()})

    async def handle_edid(request: Any) -> Any:
        if request.method == "GET":
            code, data = await asyncio.to_thread(
                unix_http_request, args.kvmd_sock, "GET", "/streamer", None, _kvmd_headers(), 5.0
            )
            return web.Response(status=code, body=data, content_type="application/json")
        body = await request.json()
        try:
            preset = validate_edid_preset(str(body.get("preset", "")))
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        _audit("edid_set", False, f"unsupported_backend:{preset}")
        return web.json_response(
            {
                "ok": False,
                "error": "edid_preset_not_supported_on_backend",
                "result": {"preset": preset, "applied": False},
            },
            status=501,
        )

    async def handle_serial(_request: Any) -> Any:
        serial_dev = getattr(args, "serial_dev", "")
        if not serial_dev:
            return web.json_response({"ok": True, "result": {"available": False, "tail": ""}})
        p = Path(serial_dev)
        if not p.exists():
            return web.json_response({"ok": False, "error": "serial_dev_missing"}, status=503)

        def _read_tail() -> str:
            with p.open("rb") as fh:
                try:
                    fh.seek(0, os.SEEK_END)
                    end = fh.tell()
                    fh.seek(max(0, end - 4096), os.SEEK_SET)
                    return fh.read(4096).decode("utf-8", errors="replace")
                except OSError:
                    # Non-seekable char device/FIFO: bounded single read.
                    return fh.read(4096).decode("utf-8", errors="replace")

        try:
            tail = await asyncio.to_thread(_read_tail)
        except OSError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=503)
        return web.json_response({"ok": True, "result": {"available": True, "tail": tail}})

    async def handle_signal(_request: Any) -> Any:
        try:
            code, data = await asyncio.to_thread(
                unix_http_request, args.kvmd_sock, "GET", "/streamer", None, _kvmd_headers(), 5.0
            )
            parsed = json.loads(data.decode("utf-8", "replace")) if code == 200 else {}
        except (OSError, ValueError):
            parsed = {}
        hdmi = ((parsed.get("result") or {}).get("streamer") or {}).get("hdmi") or {}
        source = ((parsed.get("result") or {}).get("streamer") or {}).get("source") or {}
        res_obj = source.get("resolution") or {}
        resolution = (
            f"{res_obj['width']}x{res_obj['height']}"
            if "width" in res_obj and "height" in res_obj
            else hdmi.get("real_resolution")
        )
        sig_state = classify_signal_state(
            hdmi.get("signal"),
            resolution,
            hdmi.get("cable"),
            hdmi.get("unsupported") or hdmi.get("unsupported_mode"),
        )
        return web.json_response(
            {
                "ok": True,
                "result": {
                    "signal_state": sig_state,
                    "hdmi_signal": hdmi.get("signal"),
                    "resolution": resolution,
                    "capture_gen": state["capture_gen"],
                },
            }
        )

    async def handle_kill(_request: Any) -> Any:
        state["lease_epoch"] = int(state["lease_epoch"]) + 1
        await asyncio.to_thread(_release_all_hid)
        mode_res: dict[str, Any] = {}
        mode_reverted = True
        try:
            mode_res = await asyncio.to_thread(_run_mode_ctl, "preempt")
        except Exception as exc:  # noqa: BLE001 - any ctl failure must fail closed, not crash
            mode_reverted = False
            mode_res = {"mode": "unknown", "error": str(exc)}
        _audit("kill", mode_reverted, "" if mode_reverted else "preempt_failed")
        return web.json_response(
            {
                "ok": mode_reverted,
                "result": {
                    "killed": True,
                    "mode_reverted": mode_reverted,
                    "lease_epoch": state["lease_epoch"],
                    "mode": mode_res.get("mode", "unknown"),
                },
            },
            status=200 if mode_reverted else 500,
        )

    async def handle_click(request: Any) -> Any:
        body = await request.json()
        try:
            check_coordinate_gen(body.get("capture_gen"), int(state["capture_gen"]))
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        except RuntimeError as exc:
            _audit("click", False, "coordinate_drift")
            return web.json_response(
                {"ok": False, "error": str(exc), "capture_gen": state["capture_gen"]},
                status=409,
            )
        w, h = state["last_size"]
        hx, hy = scale_coords(float(body["x"]), float(body["y"]), w, h)
        try:
            btn = validate_mouse_button(str(body.get("button", "left")))
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        clicks = 2 if body.get("double") else int(body.get("clicks", 1))
        code, _ = await asyncio.to_thread(
            _kvmd_post, f"/hid/events/send_mouse_move?to_x={hx}&to_y={hy}"
        )
        if code != 200:
            return web.json_response({"ok": False, "error": f"move failed HTTP {code}"}, status=502)
        btn_q = encode_kvmd_query(btn)
        for _ in range(max(1, clicks)):
            code, _ = await asyncio.to_thread(
                _kvmd_post, f"/hid/events/send_mouse_button?button={btn_q}"
            )
            if code != 200:
                return web.json_response(
                    {"ok": False, "error": f"click failed HTTP {code}"}, status=502
                )
        res: dict[str, Any] = {"hid_x": hx, "hid_y": hy, "button": btn, "clicks": clicks}
        if body.get("wait_stable"):
            res["settle"] = await asyncio.to_thread(
                _wait_stable, int(body.get("timeout_ms", 3000)), 1.0, None
            )
        return web.json_response({"ok": True, "result": res})

    async def handle_type(request: Any) -> Any:
        body = await request.json()
        text = str(body.get("text", ""))
        if not body.get("ignore_caps") and await asyncio.to_thread(_hid_caps_lock) is True:
            return web.json_response({"ok": False, "error": "caps_lock_on"}, status=409)
        code, _ = await asyncio.to_thread(
            _kvmd_post, "/hid/print", text.encode("utf-8"), "text/plain; charset=utf-8"
        )
        if code != 200:
            return web.json_response(
                {"ok": False, "error": f"print failed HTTP {code}"}, status=502
            )
        if body.get("enter"):
            await asyncio.to_thread(_kvmd_post, "/hid/events/send_key?key=Enter")
        res: dict[str, Any] = {"chars": len(text), "enter": bool(body.get("enter"))}
        if body.get("wait_stable"):
            res["settle"] = await asyncio.to_thread(
                _wait_stable, int(body.get("timeout_ms", 3000)), 1.0, None
            )
        return web.json_response({"ok": True, "result": res})

    async def handle_key_chord(request: Any) -> Any:
        body = await request.json()
        try:
            keys = validate_magic_hotkey(list(body.get("keys", [])), bool(body.get("force", False)))
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        except PermissionError as exc:
            _audit("key_chord", False, "sysrq_denied")
            return web.json_response({"ok": False, "error": str(exc)}, status=403)
        joined = ",".join(keys)
        try:
            code, _ = await asyncio.to_thread(
                _kvmd_post, f"/hid/events/send_shortcut?keys={encode_kvmd_query(joined)}"
            )
        except Exception:
            await asyncio.to_thread(_release_all_hid)
            _audit("key_chord", False, "hid_error_released")
            raise
        if code != 200:
            await asyncio.to_thread(_release_all_hid)
            _audit("key_chord", False, f"http_{code}_released")
            return web.json_response(
                {"ok": False, "error": f"shortcut failed HTTP {code}"}, status=502
            )
        res: dict[str, Any] = {"keys": keys}
        if body.get("wait_stable"):
            res["settle"] = await asyncio.to_thread(
                _wait_stable, int(body.get("timeout_ms", 3000)), 1.0, None
            )
        _audit("key_chord", True)
        return web.json_response({"ok": True, "result": res})

    async def handle_atx(request: Any) -> Any:
        glatx_devs = list(Path("/dev").glob("ttyUSB*")) + list(Path("/dev").glob("ttyACM*"))
        wol_cmd = args.wol_cmd or ""
        wol_available = bool(wol_cmd and Path(wol_cmd).exists())
        if request.method == "GET":
            return web.json_response(
                {
                    "ok": True,
                    "result": {
                        "glatx_present": bool(glatx_devs),
                        "serial_devices": [str(p) for p in glatx_devs],
                        "wol_available": wol_available,
                    },
                }
            )
        body = await request.json()
        try:
            action = validate_atx_action(str(body.get("action", "status")))
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        force = bool(body.get("force", False))
        if action == "status":
            return web.json_response(
                {
                    "ok": True,
                    "result": {"glatx_present": bool(glatx_devs), "wol_available": wol_available},
                }
            )
        try:
            check_atx_force(action, force)
        except PermissionError as exc:
            _audit(f"atx_{action}", False, "force_required")
            return web.json_response({"ok": False, "error": str(exc)}, status=403)
        if action == "power-short" and not glatx_devs and wol_available:
            proc = await asyncio.to_thread(
                subprocess.run, [wol_cmd], capture_output=True, text=True, timeout=10
            )
            _audit("atx_power-short", proc.returncode == 0, "wol")
            return web.json_response(
                {
                    "ok": proc.returncode == 0,
                    "result": {"via": "wol", "stdout": proc.stdout.strip()},
                }
            )
        if not glatx_devs:
            _audit(f"atx_{action}", False, "no_glatx")
            return web.json_response(
                {"ok": False, "error": "no glatx serial dongle attached"}, status=503
            )
        code, data = await asyncio.to_thread(
            _kvmd_post, f"/atx/click?button={encode_kvmd_query(action)}"
        )
        _audit(f"atx_{action}", code == 200)
        return web.json_response({"ok": code == 200, "result": data.decode("utf-8", "replace")})

    async def handle_msd(request: Any) -> Any:
        if request.method == "GET":
            code, data = await asyncio.to_thread(
                unix_http_request, args.kvmd_sock, "GET", "/msd", None, _kvmd_headers(), 5.0
            )
            return web.Response(status=code, body=data, content_type="application/json")
        body = await request.json()
        action = str(body.get("action", "unmount"))
        if action == "mount":
            try:
                allowlist = Path(getattr(args, "msd_allowlist", "/var/lib/kvmd/msd"))
                safe_img = validate_msd_mount(
                    str(body.get("image", "")), bool(body.get("force", False)), allowlist
                )
            except PermissionError as exc:
                _audit("msd_mount", False, "force_required")
                return web.json_response({"ok": False, "error": str(exc)}, status=403)
            except ValueError as exc:
                _audit("msd_mount", False, "allowlist_denied")
                return web.json_response({"ok": False, "error": str(exc)}, status=400)
            await asyncio.to_thread(
                _kvmd_post, f"/msd/set_params?image={encode_kvmd_query(str(safe_img))}&cdrom=true"
            )
            code, data = await asyncio.to_thread(_kvmd_post, "/msd/set_connected?connected=true")
            _audit("msd_mount", code == 200)
        else:
            code, data = await asyncio.to_thread(_kvmd_post, "/msd/set_connected?connected=false")
            _audit("msd_unmount", code == 200)
        return web.Response(status=code, body=data, content_type="application/json")

    app = web.Application(middlewares=[auth_mw])
    app.router.add_get("/health", handle_health)
    app.router.add_get("/signal", handle_signal)
    app.router.add_post("/kill", handle_kill)
    app.router.add_get("/mode", handle_mode_get)
    app.router.add_post("/mode", handle_mode_post)
    app.router.add_post("/heartbeat", handle_heartbeat)
    app.router.add_get("/screen", handle_screen)
    app.router.add_post("/wait-stable", handle_wait_stable)
    app.router.add_post("/click", handle_click)
    app.router.add_post("/type", handle_type)
    app.router.add_post("/key-chord", handle_key_chord)
    app.router.add_get("/atx", handle_atx)
    app.router.add_post("/atx", handle_atx)
    app.router.add_get("/msd", handle_msd)
    app.router.add_post("/msd", handle_msd)
    app.router.add_get("/bundle/latest", handle_bundle_latest)
    app.router.add_get("/edid", handle_edid)
    app.router.add_post("/edid", handle_edid)
    app.router.add_get("/serial", handle_serial)
    return app


async def _serve(args: argparse.Namespace) -> None:
    web: Any = importlib.import_module("aiohttp.web")

    app = _create_app(args)
    runner = web.AppRunner(app)
    await runner.setup()

    sock_path = Path(args.unix_sock)
    sock_path.parent.mkdir(parents=True, exist_ok=True)
    if sock_path.exists():
        sock_path.unlink()
    unix_site = web.UnixSite(runner, str(sock_path))
    await unix_site.start()
    sock_path.chmod(stat.S_IRUSR | stat.S_IWUSR)

    if args.bind:
        host, port = validate_bind_address(args.bind)
        tcp_site = web.TCPSite(runner, host, port)
        await tcp_site.start()

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop_event.set)
    try:
        await stop_event.wait()
    finally:
        with contextlib.suppress(OSError):
            await asyncio.to_thread(
                unix_http_request, args.kvmd_sock, "POST", "/hid/reset", None, None, 2.0
            )
        await runner.cleanup()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="agent-kvmd dual-mode control plane daemon")
    parser.add_argument("--unix-sock", default="/run/agent-kvm/api.sock")
    parser.add_argument("--kvmd-sock", default="/run/kvmd/kvmd.sock")
    parser.add_argument("--ustreamer-sock", default="/run/kvmd/ustreamer.sock")
    parser.add_argument("--mode-ctl", default="/usr/bin/kvm-mode-ctl")
    parser.add_argument(
        "--state-dir", default=os.environ.get("AGENT_KVM_STATE_DIR", "/run/agent-kvm")
    )
    parser.add_argument("--token-file", default="/userdata/nas-kvm-custom/agent-plane/api.token")
    parser.add_argument("--audit-file", default="")
    parser.add_argument("--msd-allowlist", default="/var/lib/kvmd/msd")
    parser.add_argument("--serial-dev", default="")
    parser.add_argument("--wol-cmd", default="")
    parser.add_argument(
        "--bind",
        default="",
        help="Optional overlay/private IP:PORT (Tailscale, Headscale, NetBird, ZeroTier, LAN)",
    )
    args = parser.parse_args(argv)
    asyncio.run(_serve(args))
    return 0


if __name__ == "__main__":
    sys.exit(main())
