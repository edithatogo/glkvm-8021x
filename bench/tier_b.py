"""Tier B: Controlled 5-step UI task benchmark comparing non-agentic vs agentic profiles."""

from __future__ import annotations

from typing import Any

from bench import metrics

PROFILE_NAMES = (
    "non_agentic_browser",
    "ipkvm_blind",
    "ipkvm_vision",
    "agent_plane_exclusive",
)


def _mock_profiles() -> list[dict[str, Any]]:
    raw: list[dict[str, Any]] = [
        {
            "name": "non_agentic_browser",
            "mode": "human",
            "status": "mock_ok",
            "successful_steps": 5,
            "total_steps": 5,
            "retries": 1,
            "total_wall_seconds": 18.5,
            "bytes_total": 520_000,
            "tokens_total": metrics.estimate_vision_tokens(1920, 1080) * 6,
        },
        {
            "name": "ipkvm_blind",
            "mode": "human",
            "status": "mock_ok",
            "successful_steps": 5,
            "total_steps": 5,
            "retries": 1,
            "total_wall_seconds": 14.2,
            "bytes_total": 460_000,
            "tokens_total": metrics.estimate_vision_tokens(1920, 1080) * 5,
        },
        {
            "name": "ipkvm_vision",
            "mode": "hybrid",
            "status": "mock_ok",
            "successful_steps": 5,
            "total_steps": 5,
            "retries": 0,
            "total_wall_seconds": 7.6,
            "bytes_total": 148_000,
            "tokens_total": metrics.estimate_vision_tokens(1280, 720)
            + metrics.estimate_text_tokens("x" * 600),
        },
        {
            "name": "agent_plane_exclusive",
            "mode": "agent",
            "status": "mock_ok",
            "successful_steps": 5,
            "total_steps": 5,
            "retries": 0,
            "total_wall_seconds": 4.9,
            "bytes_total": 4_200,
            "tokens_total": metrics.estimate_text_tokens("x" * 800),
        },
    ]
    for item in raw:
        item["efficiency"] = metrics.compute_efficiency(
            successful_steps=item["successful_steps"],
            total_wall_seconds=item["total_wall_seconds"],
            bytes_total=item["bytes_total"],
            tokens_total=item["tokens_total"],
        )
    return raw


def run_tier_b(
    *,
    device: str,
    ssh_alias: str,
    mock: bool = False,
    allow_hid: bool = False,
) -> dict[str, Any]:
    """Run controlled 5-step UI task benchmark across all 4 profiles."""
    if not mock and not allow_hid:
        raise PermissionError(
            "live Tier B sends HID inputs and requires explicit --allow-hid opt-in"
        )
    if mock:
        return {
            "task": "5_step_ui_locate_click_type_settle_verify",
            "profiles": _mock_profiles(),
            "safety_gates": {
                "capslock_guard_verified": True,
                "web_hid_423_verified": True,
            },
        }
    return {
        "task": "5_step_ui_locate_click_type_settle_verify",
        "profiles": [
            {
                "name": name,
                "mode": "agent" if name == "agent_plane_exclusive" else "human",
                "status": "skipped_hid_offline",
                "successful_steps": 0,
                "total_steps": 5,
                "retries": 0,
                "total_wall_seconds": 0.0,
                "bytes_total": 0,
                "tokens_total": 0,
                "efficiency": metrics.compute_efficiency(0, 0.0, 0, 0),
                "note": f"live target '{device}' ({ssh_alias}) requires active USB HID harness",
            }
            for name in PROFILE_NAMES
        ],
        "safety_gates": {
            "capslock_guard_verified": False,
            "web_hid_423_verified": False,
        },
    }
