"""Normalize legacy summary values for display, without inventing observations."""

from __future__ import annotations

import math
from typing import Any

_LATENCY_KEYS = ("p50_ms", "p95_ms", "mean_ms")


def _nonnegative_number(value: object) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def capture_view(row: dict[str, Any]) -> dict[str, Any]:
    """Return a display-only projection; the original JSON remains unchanged."""
    latency = row.get("latency")
    if not isinstance(latency, dict):
        latency = {}
    count = latency.get("count")
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        count = None
    status = row.get("status")
    reported = status == "ok" and count is not None and count > 0
    values = {
        key: _nonnegative_number(latency.get(key)) if reported else None for key in _LATENCY_KEYS
    }
    byte_count = _nonnegative_number(row.get("bytes_mean")) if reported else None
    token_count = _nonnegative_number(row.get("tokens_mean")) if reported else None
    if isinstance(status, str) and status.startswith("skipped"):
        disposition = "skipped"
    elif status == "unavailable":
        disposition = "unavailable"
    elif reported and all(
        value is not None for value in (*values.values(), byte_count, token_count)
    ):
        disposition = "reported_summary"
    else:
        disposition = "incomplete"
    return {
        "measurement_status": disposition,
        "sample_count": count,
        "latency": values,
        "bytes_mean": byte_count,
        "tokens_mean": token_count,
        "raw_observations_established": False,
    }
