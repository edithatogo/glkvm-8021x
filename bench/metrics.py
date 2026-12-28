"""Latency percentiles, token estimators, efficiency ratios, and SoC headroom deltas."""

from __future__ import annotations

import math
import statistics
from typing import Any


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    rank = (len(sorted_vals) - 1) * pct
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (rank - lo)


def compute_latency_stats(samples_ms: list[float]) -> dict[str, Any]:
    if not samples_ms:
        return {
            "count": 0,
            "p50_ms": 0.0,
            "p95_ms": 0.0,
            "p99_ms": 0.0,
            "p999_ms": 0.0,
            "mean_ms": 0.0,
            "stddev_ms": 0.0,
        }
    ordered = sorted(float(x) for x in samples_ms)
    mean = statistics.fmean(ordered)
    stddev = statistics.pstdev(ordered) if len(ordered) > 1 else 0.0
    return {
        "count": len(ordered),
        "p50_ms": round(_percentile(ordered, 0.50), 3),
        "p95_ms": round(_percentile(ordered, 0.95), 3),
        "p99_ms": round(_percentile(ordered, 0.99), 3),
        "p999_ms": round(_percentile(ordered, 0.999), 3),
        "mean_ms": round(mean, 3),
        "stddev_ms": round(stddev, 3),
    }


def compute_glass_to_glass_breakdown(
    *,
    capture_ms: float | None,
    encode_ms: float | None,
    transport_ms: float | None,
    decode_ms: float | None,
    hid_return_ms: float | None,
) -> dict[str, Any]:
    """Compute per-stage and total glass-to-glass latency breakdown (#13)."""
    raw_stages: dict[str, float | None] = {
        "capture_ms": capture_ms,
        "encode_ms": encode_ms,
        "transport_ms": transport_ms,
        "decode_ms": decode_ms,
        "hid_return_ms": hid_return_ms,
    }
    missing = [key for key, val in raw_stages.items() if val is None]
    out: dict[str, Any] = {}
    total = 0.0
    for key, val in raw_stages.items():
        if val is None:
            out[key] = None
            continue
        fval = float(val)
        if fval < 0.0 or not math.isfinite(fval):
            raise ValueError(f"{key} must be a finite non-negative number")
        out[key] = round(fval, 3)
        total += fval
    if missing:
        out["total_ms"] = None
        out["missing_stages"] = missing
    else:
        out["total_ms"] = round(total, 3)
    return out


def estimate_vision_tokens(width: int, height: int, *, skipped: bool = False) -> int:
    """Estimate vision tokens using the 512px tile formula; returns 0 when skipped."""
    if skipped or width <= 0 or height <= 0:
        return 0
    tiles = math.ceil(width / 512) * math.ceil(height / 512)
    return tiles * 170 + 85


def estimate_text_tokens(text: str) -> int:
    """Estimate text tokens conservatively at 1 token per 4 characters."""
    if not text:
        return 0
    return math.ceil(len(text) / 4)


def compute_efficiency(
    successful_steps: int,
    total_wall_seconds: float,
    bytes_total: int,
    tokens_total: int,
) -> dict[str, float | None]:
    eam = (
        round(successful_steps / (total_wall_seconds / 60.0), 3)
        if successful_steps > 0 and total_wall_seconds > 0
        else 0.0
    )
    kb_per_action = (
        round((bytes_total / 1024.0) / successful_steps, 3) if successful_steps > 0 else None
    )
    tokens_per_action = round(tokens_total / successful_steps, 3) if successful_steps > 0 else None
    return {
        "eam": eam,
        "kb_per_action": kb_per_action,
        "tokens_per_action": tokens_per_action,
    }


def _diff_opt(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return round(b - a, 3)


def compute_soc_delta(
    baseline: dict[str, float | None],
    candidate: dict[str, float | None],
) -> dict[str, float | None]:
    """Compute headroom reclaimed by candidate mode vs baseline mode."""
    base_cpu = baseline.get("cpu_pct")
    cand_cpu = candidate.get("cpu_pct")
    base_mem = baseline.get("mem_available_mib")
    cand_mem = candidate.get("mem_available_mib")
    return {
        "cpu_pct_saved": round(base_cpu - cand_cpu, 3)
        if base_cpu is not None and cand_cpu is not None
        else None,
        "mem_mib_reclaimed": round(cand_mem - base_mem, 3)
        if base_mem is not None and cand_mem is not None
        else None,
        "load_1m_delta": _diff_opt(baseline.get("load_1m"), candidate.get("load_1m")),
        "temp_c_delta": _diff_opt(baseline.get("temp_c"), candidate.get("temp_c")),
    }


def _levenshtein(a: list[str] | str, b: list[str] | str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def compute_ocr_accuracy(reference: str, hypothesis: str) -> dict[str, float]:
    """Compute Character Error Rate (CER) and Word Error Rate (WER) for OCR evaluation."""
    ref_c = reference.strip()
    hyp_c = hypothesis.strip()
    cer = (
        0.0
        if not ref_c and not hyp_c
        else (1.0 if not ref_c else _levenshtein(ref_c, hyp_c) / len(ref_c))
    )
    ref_w = ref_c.split()
    hyp_w = hyp_c.split()
    wer = (
        0.0
        if not ref_w and not hyp_w
        else (1.0 if not ref_w else _levenshtein(ref_w, hyp_w) / len(ref_w))
    )
    return {"cer": round(cer, 4), "wer": round(wer, 4)}
