#!/usr/bin/env python3
"""Verify pinned upstream KVM source trees against the API contracts ipkvm depends on."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

CONTRACTS: dict[str, dict[str, tuple[str, ...]]] = {
    "pikvm": {
        "kvmd/apps/kvmd/api/streamer.py": (
            '@exposed_http("GET", "/streamer")',
            "/streamer/snapshot",
            "/streamer/ocr",
        ),
        "kvmd/apps/kvmd/api/hid.py": (
            "/hid",
            "/hid/print",
            "/hid/events/send_key",
            "/hid/events/send_shortcut",
            "/hid/events/send_mouse_button",
        ),
        "kvmd/apps/kvmd/api/atx.py": (),
        "kvmd/apps/kvmd/api/msd.py": (),
        "kvmd/apps/kvmd/api/auth.py": (),
    },
    "jetkvm": {
        "go.mod": ("module github.com/jetkvm/kvm",),
        "api_http.go": ('"jsonrpc": "2.0"',),
        "api_mcp.go": (),
        "api_stream.go": (),
        "api_access_test.go": (),
    },
    "nanokvm": {
        "server/go.mod": ("module NanoKVM-Server",),
        "server/router/vm.go": ('"/vm/info"', '"/vm/gpio"', '"/vm/screen"'),
        "server/router/hid.go": ('"/hid/paste"', '"/hid/leds"'),
        "server/router/storage.go": (
            '"/storage/media"',
            '"/storage/media/mount"',
            '"/storage/media/eject"',
        ),
    },
    "tinypilot": {
        "app/api.py": (
            "@api_blueprint.route('/auth'",
            "@api_blueprint.route('/shutdown'",
            "@api_blueprint.route('/restart'",
        ),
        "app/js_to_hid.py": (),
        "app/atomic_file.py": (),
    },
    "blikvm": {
        "package.json": ('"name": "blikvm-server"',),
        "src/server/server.js": ("'/api/login'", "'/api/auth/state'"),
        "src/server/keyboard.js": (),
        "src/server/mouse.js": (),
        "src/server/kvmd_event_listenner.js": (),
    },
}

PYTHON_SYNTAX_PLATFORMS: frozenset[str] = frozenset({"pikvm", "tinypilot"})


def verify_platform(platform: str, upstream_root: Path) -> list[str]:
    """Return a list of contract violations for ``platform`` under ``upstream_root``."""
    spec = CONTRACTS.get(platform)
    if spec is None:
        supported = ", ".join(sorted(CONTRACTS))
        return [f"unknown platform '{platform}' (expected one of: {supported})"]
    if not upstream_root.is_dir():
        return [f"upstream root directory does not exist: {upstream_root}"]

    errors: list[str] = []
    check_py_syntax = platform in PYTHON_SYNTAX_PLATFORMS
    for rel_path, needles in spec.items():
        fpath = upstream_root / rel_path
        if not fpath.is_file():
            errors.append(f"missing required file: {rel_path}")
            continue
        content = fpath.read_text(encoding="utf-8", errors="replace")
        if check_py_syntax and fpath.suffix == ".py":
            try:
                ast.parse(content, filename=rel_path)
            except SyntaxError as exc:
                errors.append(f"python syntax error in {rel_path}: {exc}")
        errors.extend(
            f"missing expected marker {needle!r} in {rel_path}"
            for needle in needles
            if needle not in content
        )
    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(
            "usage: verify_upstream_contracts.py <platform> <upstream_root>",
            file=sys.stderr,
        )
        return 2
    platform, root_str = args
    errors = verify_platform(platform, Path(root_str))
    if errors:
        for err in errors:
            print(f"FAIL [{platform}]: {err}", file=sys.stderr)
        return 1
    file_count = len(CONTRACTS[platform])
    print(f"PASS [{platform}]: verified {file_count} upstream contract files under {root_str}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
