"""Standardized visual scene corpus and cross-device baseline metadata validation (#16)."""

from __future__ import annotations

from typing import Any

REQUIRED_BASELINE_METADATA = (
    "device",
    "firmware_version",
    "codec",
    "resolution",
    "network_mode",
)

SCENE_CORPUS: tuple[dict[str, Any], ...] = (
    {
        "id": "static_text",
        "description": "High-contrast BIOS/console text for OCR accuracy and idle diff baseline.",
        "resolution": "1280x720",
        "expected_tokens": ["IPKVM-TESTBED", "READY"],
        "expected_diff_pct": 0.0,
    },
    {
        "id": "modal_dialog",
        "description": "Centered confirmation modal for crop and dirty-rect tests.",
        "resolution": "1280x720",
        "expected_tokens": ["CONFIRM", "CANCEL"],
        "expected_diff_pct": 18.0,
    },
    {
        "id": "terminal_scroll",
        "description": "Monospace terminal scroll for stabilization and latency tracking.",
        "resolution": "1280x720",
        "expected_tokens": ["STATUS", "OK"],
        "expected_diff_pct": 42.0,
    },
    {
        "id": "gradient_ramp",
        "description": "Smooth gradient frame stressing encoder bitrate and quantization.",
        "resolution": "1280x720",
        "expected_tokens": [],
        "expected_diff_pct": 5.0,
    },
    {
        "id": "bios_uefi_transition",
        "description": "BIOS/UEFI mode-switch and boot menu frame changes for pre-OS recovery.",
        "resolution": "1280x720",
        "expected_tokens": ["BIOS", "BOOT"],
        "expected_diff_pct": 65.0,
    },
    {
        "id": "high_motion_video",
        "description": "Full-motion frame sequence stressing capture FPS and tail latency.",
        "resolution": "1280x720",
        "expected_tokens": [],
        "expected_diff_pct": 85.0,
    },
)


def list_scenes() -> list[dict[str, Any]]:
    return [dict(scene) for scene in SCENE_CORPUS]


def validate_baseline_metadata(meta: dict[str, Any]) -> dict[str, str]:
    """Validate required cross-device metadata keys for published baselines."""
    missing = [key for key in REQUIRED_BASELINE_METADATA if not str(meta.get(key, "")).strip()]
    if missing:
        raise ValueError(f"missing required baseline metadata keys: {', '.join(missing)}")
    return {key: str(meta[key]).strip() for key in REQUIRED_BASELINE_METADATA}
