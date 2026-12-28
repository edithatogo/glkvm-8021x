"""Layered SOTA agentic IP-KVM benchmark schema (L1–L5) without composite weighting."""

from __future__ import annotations

from typing import Any

from bench import metrics

OVERLAY_BACKENDS: tuple[str, ...] = (
    "lan",
    "tailscale",
    "headscale",
    "netbird",
    "zerotier",
    "octelium_gateway",
)

PARETO_AXES: tuple[str, ...] = (
    "control_loop_latency",
    "perception_accuracy",
    "context_and_token_cost",
    "compute_and_power_efficiency",
    "recovery_and_zero_lockout",
    "security_and_identity_overhead",
    "standards_conformance",
    "long_horizon_reliability",
)


def _layer_entry(
    layer: str,
    label: str,
    *,
    source: str,
    layer_metrics: dict[str, Any],
    sota_targets: dict[str, Any],
) -> dict[str, Any]:
    vals = list(layer_metrics.values())
    measured_count = sum(1 for v in vals if v is not None)
    if measured_count == 0:
        status = "unmeasured"
    elif measured_count == len(vals):
        status = "measured"
    else:
        status = "partial"
    return {
        "layer": layer,
        "label": label,
        "status": status,
        "source": source,
        "metrics": layer_metrics,
        "sota_targets": sota_targets,
    }


def _mock_layers(codec: str, resolution: str, overlay: str) -> list[dict[str, Any]]:
    ocr = metrics.compute_ocr_accuracy("System Ready: Login", "System Ready: Login")
    return [
        _layer_entry(
            "L1_hardware_capture",
            "Hardware, Capture & Power",
            source="mock",
            layer_metrics={
                "capture_standard": "hdmi_2.1",
                "resolution": resolution,
                "refresh_hz": 60,
                "multi_display_count": 1,
                "hdr_vrr_supported": True,
                "codec": codec,
                "zero_copy_dma_buf": True,
                "npu_tops": 4.0,
                "power_draw_watts": 4.5,
                "thermal_headroom_c": 28.0,
                "dual_bank_ab_firmware": True,
                "usb_mux_gadget": True,
                "oob_telemetry_bus": True,
            },
            sota_targets={
                "capture_standard": "hdmi_2.1_or_dp_2.1",
                "refresh_hz": 60,
                "codec": "av1_or_h265",
                "zero_copy_dma_buf": True,
                "npu_tops": 4.0,
                "power_draw_watts": 6.0,
                "dual_bank_ab_firmware": True,
            },
        ),
        _layer_entry(
            "L2_transport_overlay",
            "Transport & Overlay Networking",
            source="mock",
            layer_metrics={
                "streaming_protocol": "webrtc_whip_whep",
                "overlay_backend": overlay,
                "connect_latency_ms": 180.0,
                "reconnect_ms": 420.0,
                "failover_8021x_ms": 2100.0,
                "head_of_line_blocking": False,
                "cellular_oob_ready": False,
            },
            sota_targets={
                "streaming_protocol": "moq_or_webrtc_whip_whep",
                "connect_latency_ms": 250.0,
                "reconnect_ms": 500.0,
                "failover_8021x_ms": 5000.0,
                "head_of_line_blocking": False,
            },
        ),
        _layer_entry(
            "L3_perception_grounding",
            "Perception & Grounding",
            source="mock",
            layer_metrics={
                "ocr_cer": ocr["cer"],
                "ocr_wer": ocr["wer"],
                "bbox_recall": 0.96,
                "bbox_iou": 0.88,
                "change_fp_rate": 0.01,
                "change_fn_rate": 0.01,
                "diff_only_hit_rate": 0.92,
                "on_device_redaction": True,
            },
            sota_targets={
                "ocr_cer": 0.02,
                "ocr_wer": 0.05,
                "bbox_recall": 0.95,
                "bbox_iou": 0.85,
                "change_fp_rate": 0.02,
                "change_fn_rate": 0.02,
                "diff_only_hit_rate": 0.90,
            },
        ),
        _layer_entry(
            "L4_agent_protocol_efficiency",
            "Agent Protocol & Efficiency",
            source="mock",
            layer_metrics={
                "protocol": "on_device_mcp",
                "capability_discovery": True,
                "precondition_postcondition_support": True,
                "idempotent_retries": True,
                "act_and_wait_settle_ms": 145.0,
                "hid_jitter_ms": 1.8,
                "hid_drop_rate": 0.0,
                "bytes_per_call": 180.0,
                "tokens_per_task": 420.0,
                "round_trips_to_goal": 5,
            },
            sota_targets={
                "protocol": "on_device_mcp",
                "capability_discovery": True,
                "precondition_postcondition_support": True,
                "idempotent_retries": True,
                "act_and_wait_settle_ms": 200.0,
                "hid_jitter_ms": 5.0,
                "hid_drop_rate": 0.0,
            },
        ),
        _layer_entry(
            "L5_security_resilience_standards",
            "Security, Resilience & Standards",
            source="mock",
            layer_metrics={
                "root_of_trust": "tpm2_discrete",
                "measured_boot": True,
                "attestation_ms": 85.0,
                "mtls_handshake_ms": 24.0,
                "pq_tls_ready": True,
                "slsa_signed_firmware": True,
                "session_isolation_pass": True,
                "redfish_conformant": True,
                "openbmc_sol_conformant": True,
                "watchdog_revert_ms": 480.0,
                "ab_rollback_ms": 18000.0,
                "usb_reenum_success_rate": 1.0,
                "soak_72h_rss_slope_mib_per_hr": 0.05,
            },
            sota_targets={
                "root_of_trust": "tpm2_discrete_or_se",
                "measured_boot": True,
                "pq_tls_ready": True,
                "slsa_signed_firmware": True,
                "session_isolation_pass": True,
                "redfish_conformant": True,
                "usb_reenum_success_rate": 1.0,
                "soak_72h_rss_slope_mib_per_hr": 0.25,
            },
        ),
    ]


def _live_layers(codec: str, resolution: str, overlay: str) -> list[dict[str, Any]]:
    """Honest live-mode schema: populate only known metadata, leave unprobed fields None."""
    return [
        _layer_entry(
            "L1_hardware_capture",
            "Hardware, Capture & Power",
            source="hardware",
            layer_metrics={
                "capture_standard": None,
                "resolution": resolution if resolution != "unknown" else None,
                "refresh_hz": None,
                "multi_display_count": None,
                "hdr_vrr_supported": None,
                "codec": codec or None,
                "zero_copy_dma_buf": None,
                "npu_tops": None,
                "power_draw_watts": None,
                "thermal_headroom_c": None,
                "dual_bank_ab_firmware": None,
                "usb_mux_gadget": None,
                "oob_telemetry_bus": None,
            },
            sota_targets={
                "capture_standard": "hdmi_2.1_or_dp_2.1",
                "refresh_hz": 60,
                "codec": "av1_or_h265",
                "zero_copy_dma_buf": True,
                "npu_tops": 4.0,
                "power_draw_watts": 6.0,
                "dual_bank_ab_firmware": True,
            },
        ),
        _layer_entry(
            "L2_transport_overlay",
            "Transport & Overlay Networking",
            source="hardware",
            layer_metrics={
                "streaming_protocol": None,
                "overlay_backend": overlay or None,
                "connect_latency_ms": None,
                "reconnect_ms": None,
                "failover_8021x_ms": None,
                "head_of_line_blocking": None,
                "cellular_oob_ready": None,
            },
            sota_targets={
                "streaming_protocol": "moq_or_webrtc_whip_whep",
                "connect_latency_ms": 250.0,
                "reconnect_ms": 500.0,
                "failover_8021x_ms": 5000.0,
                "head_of_line_blocking": False,
            },
        ),
        _layer_entry(
            "L3_perception_grounding",
            "Perception & Grounding",
            source="hardware",
            layer_metrics={
                "ocr_cer": None,
                "ocr_wer": None,
                "bbox_recall": None,
                "bbox_iou": None,
                "change_fp_rate": None,
                "change_fn_rate": None,
                "diff_only_hit_rate": None,
                "on_device_redaction": None,
            },
            sota_targets={
                "ocr_cer": 0.02,
                "ocr_wer": 0.05,
                "bbox_recall": 0.95,
                "bbox_iou": 0.85,
                "change_fp_rate": 0.02,
                "change_fn_rate": 0.02,
                "diff_only_hit_rate": 0.90,
            },
        ),
        _layer_entry(
            "L4_agent_protocol_efficiency",
            "Agent Protocol & Efficiency",
            source="hardware",
            layer_metrics={
                "protocol": None,
                "capability_discovery": None,
                "precondition_postcondition_support": None,
                "idempotent_retries": None,
                "act_and_wait_settle_ms": None,
                "hid_jitter_ms": None,
                "hid_drop_rate": None,
                "bytes_per_call": None,
                "tokens_per_task": None,
                "round_trips_to_goal": None,
            },
            sota_targets={
                "protocol": "on_device_mcp",
                "capability_discovery": True,
                "precondition_postcondition_support": True,
                "idempotent_retries": True,
                "act_and_wait_settle_ms": 200.0,
                "hid_jitter_ms": 5.0,
                "hid_drop_rate": 0.0,
            },
        ),
        _layer_entry(
            "L5_security_resilience_standards",
            "Security, Resilience & Standards",
            source="hardware",
            layer_metrics={
                "root_of_trust": None,
                "measured_boot": None,
                "attestation_ms": None,
                "mtls_handshake_ms": None,
                "pq_tls_ready": None,
                "slsa_signed_firmware": None,
                "session_isolation_pass": None,
                "redfish_conformant": None,
                "openbmc_sol_conformant": None,
                "watchdog_revert_ms": None,
                "ab_rollback_ms": None,
                "usb_reenum_success_rate": None,
                "soak_72h_rss_slope_mib_per_hr": None,
            },
            sota_targets={
                "root_of_trust": "tpm2_discrete_or_se",
                "measured_boot": True,
                "pq_tls_ready": True,
                "slsa_signed_firmware": True,
                "session_isolation_pass": True,
                "redfish_conformant": True,
                "usb_reenum_success_rate": 1.0,
                "soak_72h_rss_slope_mib_per_hr": 0.25,
            },
        ),
    ]


def run_layered_profile(
    *,
    codec: str = "mjpeg",
    resolution: str = "unknown",
    overlay: str = "lan",
    mock: bool = False,
) -> dict[str, Any]:
    """Return separated L1–L5 agentic IP-KVM benchmark layers (never leaks mock into live)."""
    if overlay not in OVERLAY_BACKENDS:
        raise ValueError(f"unsupported overlay backend: {overlay!r}")
    layers = (
        _mock_layers(codec, resolution, overlay)
        if mock
        else _live_layers(codec, resolution, overlay)
    )
    return {
        "schema_version": 1,
        "source": "mock" if mock else "hardware",
        "composite_weighting": False,
        "pareto_axes": list(PARETO_AXES),
        "supported_overlays": list(OVERLAY_BACKENDS),
        "layers": layers,
    }
