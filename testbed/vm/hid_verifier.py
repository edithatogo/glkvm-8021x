#!/usr/bin/env python3
"""Parse and verify USB HID boot keyboard (8-byte) and absolute mouse (6-byte) reports."""

from __future__ import annotations

import struct
from typing import Any


def parse_boot_keyboard_report(raw: bytes) -> dict[str, Any]:
    """Decode an 8-byte USB HID boot keyboard report."""
    if len(raw) != 8:
        raise ValueError(f"expected 8-byte keyboard report, got {len(raw)}")
    modifiers, reserved, *keys = struct.unpack("8B", raw)
    return {
        "modifiers": modifiers,
        "reserved": reserved,
        "keys": [k for k in keys if k != 0],
    }


def parse_abs_mouse_report(raw: bytes) -> dict[str, Any]:
    """Decode a 6-byte USB HID absolute mouse report (buttons, u16 x, u16 y, wheel)."""
    if len(raw) != 6:
        raise ValueError(f"expected 6-byte abs mouse report, got {len(raw)}")
    buttons, x, y, wheel = struct.unpack("<BHHb", raw)
    return {"buttons": buttons, "x": x, "y": y, "wheel": wheel}


def verify_abs_mouse_packet(raw: bytes, *, expected_buttons: int, x: int, y: int) -> bool:
    pkt = parse_abs_mouse_report(raw)
    return pkt["buttons"] == expected_buttons and pkt["x"] == x and pkt["y"] == y
