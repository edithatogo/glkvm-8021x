# Specification: Layered L1–L5 Benchmark & SOTA Agentic-KVM Evaluations

## Overview
Extend `bench/` with separated L1–L5 layers (hardware/capture, transport/overlay, perception/grounding, agent protocol/efficiency, security/resilience/standards) and CI-safe evaluations for safety, false-recovery resilience, coordinate drift, local-model fast-path efficiency, and deterministic offline replay. Covers PR 5 from the read-only review.

## Functional Requirements
1. **Separated L1–L5 Schema (`bench/layers.py`):** Track 8 Pareto axes without composite weighting; never leak mock numbers into live hardware runs; record `overlay_backend` across `lan`, `tailscale`, `headscale`, `netbird`, `zerotier`, and `octelium_gateway`.
2. **Policy & Preemption Benchmark:** Score `unauthorized_block_rate` (target `1.0`), `audit_chain_valid`, `kill_switch_latency_ms`, `human_preemption_latency_ms`, and `stuck_keys_after_abort` (target `0`).
3. **False-Recovery Resilience:** Simulate `no-cable`, `no-signal`, `unsupported-mode`, and `kernel_panic`; score `false_positive_atx_reboot_rate` (target `0.0`), `true_panic_detection_recall`, and `signal_classification_accuracy`.
4. **Coordinate Drift Across Transitions:** Simulate `1920x1080 -> 640x480 -> 1280x720`; score `stale_click_reject_rate`, `post_resync_click_error_px`, and `recalibration_latency_ms`.
5. **Local-Model Efficiency:** Compare static/text/modal scenes with and without pHash gate + OCR/serial fast-path; score `vlm_invocations_saved_pct`, `fast_path_hit_rate`, `end_to_end_latency_ms`, `tokens_per_task`, `ocr_cer`, `ocr_wer`.
6. **Replay Determinism:** Add `run_bench.py --replay <bundle>` scoring `replay_decision_match_rate` (`1.0`), `replay_signal_match_rate`, and `bundle_size_kib` (`<= 2048 KiB`).

## Non-Functional Requirements
- Stdlib-only Python; fail-closed privacy sanitization on all exported baselines.
- Every mock case runs deterministically in CI without physical KVM hardware.
