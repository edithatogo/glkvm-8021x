# IP-KVM Efficiency Benchmark (golden-kvm)

## Legacy evidence scope

- Declared evidence class: `synthetic data present; unverified`.
- **Declared source:** `unverified`
- Physical performance qualification: not established by legacy summaries.
- Legacy summaries do not establish a qualified comparative ranking.
- Sample counts are reported counts, not independent replications.
- Raw observations and inferential uncertainty are not established.

## Layered SOTA Agentic-KVM Profile (L1–L5, No Composite Weighting)

- **Source:** `mock`
- **Pareto axes:** `control_loop_latency, perception_accuracy, context_and_token_cost, compute_and_power_efficiency, recovery_and_zero_lockout, security_and_identity_overhead, standards_conformance, long_horizon_reliability`

### L1_hardware_capture — Hardware, Capture & Power (`measured`)

| Metric | Value | SOTA Target |
| --- | --- | --- |
| `capture_standard` | `hdmi_2.1` | `hdmi_2.1_or_dp_2.1` |
| `resolution` | `3840x2160` | `n/a` |
| `refresh_hz` | `60` | `60` |
| `multi_display_count` | `1` | `n/a` |
| `hdr_vrr_supported` | `True` | `n/a` |
| `codec` | `av1` | `av1_or_h265` |
| `zero_copy_dma_buf` | `True` | `True` |
| `npu_tops` | `4.00` | `4.00` |
| `power_draw_watts` | `4.50` | `6.00` |
| `thermal_headroom_c` | `28.00` | `n/a` |
| `dual_bank_ab_firmware` | `True` | `True` |
| `usb_mux_gadget` | `True` | `n/a` |
| `oob_telemetry_bus` | `True` | `n/a` |

### L2_transport_overlay — Transport & Overlay Networking (`measured`)

| Metric | Value | SOTA Target |
| --- | --- | --- |
| `streaming_protocol` | `webrtc_whip_whep` | `moq_or_webrtc_whip_whep` |
| `overlay_backend` | `netbird` | `n/a` |
| `connect_latency_ms` | `180.00` | `250.00` |
| `reconnect_ms` | `420.00` | `500.00` |
| `failover_8021x_ms` | `2100.00` | `5000.00` |
| `head_of_line_blocking` | `False` | `False` |
| `cellular_oob_ready` | `False` | `n/a` |

### L3_perception_grounding — Perception & Grounding (`measured`)

| Metric | Value | SOTA Target |
| --- | --- | --- |
| `ocr_cer` | `0.00` | `0.02` |
| `ocr_wer` | `0.00` | `0.05` |
| `bbox_recall` | `0.96` | `0.95` |
| `bbox_iou` | `0.88` | `0.85` |
| `change_fp_rate` | `0.01` | `0.02` |
| `change_fn_rate` | `0.01` | `0.02` |
| `diff_only_hit_rate` | `0.92` | `0.90` |
| `on_device_redaction` | `True` | `n/a` |

### L4_agent_protocol_efficiency — Agent Protocol & Efficiency (`measured`)

| Metric | Value | SOTA Target |
| --- | --- | --- |
| `protocol` | `on_device_mcp` | `on_device_mcp` |
| `capability_discovery` | `True` | `True` |
| `precondition_postcondition_support` | `True` | `True` |
| `idempotent_retries` | `True` | `True` |
| `act_and_wait_settle_ms` | `145.00` | `200.00` |
| `hid_jitter_ms` | `1.80` | `5.00` |
| `hid_drop_rate` | `0.00` | `0.00` |
| `bytes_per_call` | `180.00` | `n/a` |
| `tokens_per_task` | `420.00` | `n/a` |
| `round_trips_to_goal` | `5` | `n/a` |

### L5_security_resilience_standards — Security, Resilience & Standards (`measured`)

| Metric | Value | SOTA Target |
| --- | --- | --- |
| `root_of_trust` | `tpm2_discrete` | `tpm2_discrete_or_se` |
| `measured_boot` | `True` | `True` |
| `attestation_ms` | `85.00` | `n/a` |
| `mtls_handshake_ms` | `24.00` | `n/a` |
| `pq_tls_ready` | `True` | `True` |
| `slsa_signed_firmware` | `True` | `True` |
| `session_isolation_pass` | `True` | `True` |
| `redfish_conformant` | `True` | `True` |
| `openbmc_sol_conformant` | `True` | `n/a` |
| `watchdog_revert_ms` | `480.00` | `n/a` |
| `ab_rollback_ms` | `18000.00` | `n/a` |
| `usb_reenum_success_rate` | `1.00` | `1.00` |
| `soak_72h_rss_slope_mib_per_hr` | `0.05` | `0.25` |
