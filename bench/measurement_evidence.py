"""Offline observation analysis and honest display of legacy summaries."""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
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


def task_view(row: dict[str, Any]) -> dict[str, Any]:
    """Project Tier B summaries; skipped tasks do not have observed zero performance."""
    counts = {}
    for key in ("successful_steps", "total_steps"):
        value = row.get(key)
        counts[key] = value if type(value) is int and value >= 0 else None
    successes, total = counts["successful_steps"], counts["total_steps"]
    reported = (
        row.get("status") in ("ok", "mock_ok")
        and successes is not None
        and total is not None
        and successes <= total
    )
    efficiency = row.get("efficiency")
    if not isinstance(efficiency, dict):
        efficiency = {}
    elapsed = _nonnegative_number(row.get("total_wall_seconds")) if reported else None
    denominators = {"eam": elapsed, "kb_per_action": successes, "tokens_per_action": successes}
    return {
        "successful_steps": successes if reported else None,
        "total_steps": total,
        "total_wall_seconds": elapsed,
        "efficiency": {
            key: _nonnegative_number(efficiency.get(key))
            if reported and denominator is not None and denominator > 0
            else None
            for key, denominator in denominators.items()
        },
    }


def _identifier(value: Any, field: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}", value):
        raise ValueError(f"{field} must be a nonempty redacted identifier")
    return value


def _latency(value: Any, field: str) -> float:
    if _nonnegative_number(value) is None:
        raise ValueError(f"{field} must be a finite nonnegative number")
    try:
        converted = float(value)
    except OverflowError as exc:
        raise ValueError(f"{field} must be representable as a finite number") from exc
    if not math.isfinite(converted):
        raise ValueError(f"{field} must be a finite nonnegative number")
    return converted


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return ordered[middle - 1] / 2 + ordered[middle] / 2


def _median_ci95(values: list[float]) -> tuple[list[float] | None, float | None]:
    """Exact binomial order-statistic coverage, conditional on iid sampling units."""
    ordered = sorted(values)
    n = len(ordered)
    denominator = 1 << n
    tail = 0
    combination = 1
    interval, coverage = None, None
    for k in range(1, n // 2 + 1):
        tail += combination
        numerator = denominator - 2 * tail
        if numerator * 20 < denominator * 19:
            break
        interval = [ordered[k - 1], ordered[n - k]]
        coverage = numerator / denominator
        combination = combination * (n - k + 1) // k
    return interval, coverage


def _condition_summary(
    condition: str, rows: list[dict[str, Any]], independence: str
) -> dict[str, Any]:
    by_unit: dict[str, list[float]] = defaultdict(list)
    statuses = Counter(row["status"] for row in rows)
    missing_reasons: Counter[str] = Counter()
    for row in rows:
        if row["status"] == "observed":
            by_unit[row["unit_id"]].append(_latency(row["value_ms"], "value_ms"))
        else:
            missing_reasons[row["missing_reason"]] += 1
    values = [value for repeated in by_unit.values() for value in repeated]
    unit_medians = [
        median for repeated in by_unit.values() if (median := _median(repeated)) is not None
    ]
    missing_count = len(rows) - len(values)
    reason = None
    if independence != "declared_independent_units":
        reason = "independence_not_declared"
    elif missing_count:
        reason = "missing_observations"
    elif len({len(repeated) for repeated in by_unit.values()}) > 1:
        reason = "unequal_repeat_counts"
    elif len(unit_medians) < 6:
        reason = "fewer_than_six_observed_units"
    interval, coverage = (None, None) if reason else _median_ci95(unit_medians)
    return {
        "condition_id": condition,
        "listed_count": len(rows),
        "attempted_count": sum(statuses[s] for s in ("observed", "failed", "unavailable")),
        "observed_count": len(values),
        "missing_count": missing_count,
        "status_counts": dict(sorted(statuses.items())),
        "missing_reason_counts": dict(sorted(missing_reasons.items())),
        "observed_unit_count": len(unit_medians),
        "minimum_ms": min(values) if values else None,
        "maximum_ms": max(values) if values else None,
        "median_of_unit_medians_ms": _median(unit_medians),
        "median_ci95_ms": interval,
        "ci_coverage_lower_bound": coverage,
        "ci_withheld_reason": reason,
    }


def _validate_metadata(dataset: dict[str, Any]) -> None:
    fields = {
        "schema_version",
        "evidence_class",
        "source_commit",
        "protocol_sha256",
        "environment_sha256",
        "independence",
        "sampling_unit_definition",
        "sample_size_rationale",
        "order_and_warmup_policy",
        "condition_definition",
        "measurement_uncertainty_ms",
        "observations",
    }
    if not isinstance(dataset, dict) or set(dataset) != fields:
        raise ValueError("observation dataset fields must match version 1")
    if type(dataset["schema_version"]) is not int or dataset["schema_version"] != 1:
        raise ValueError("schema_version must be integer 1")
    for field, length in (
        ("source_commit", 40),
        ("protocol_sha256", 64),
        ("environment_sha256", 64),
    ):
        value = dataset.get(field)
        if not isinstance(value, str) or not re.fullmatch(rf"[0-9a-f]{{{length}}}", value):
            raise ValueError(f"{field} must have an immutable hexadecimal identity")
    for field in (
        "sampling_unit_definition",
        "sample_size_rationale",
        "order_and_warmup_policy",
        "condition_definition",
    ):
        value = dataset.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a nonempty declaration")
    if dataset.get("evidence_class") not in ("synthetic", "simulator", "physical"):
        raise ValueError("evidence_class must distinguish synthetic, simulator and physical")
    independence = dataset.get("independence")
    if independence not in ("declared_independent_units", "unknown"):
        raise ValueError("independence must be declared_independent_units or unknown")
    uncertainty = dataset["measurement_uncertainty_ms"]
    if uncertainty is not None:
        _latency(uncertainty, "measurement_uncertainty_ms")


def analyze_observations(dataset: dict[str, Any]) -> dict[str, Any]:
    """Validate v1 latency observations and analyze separate conditions, without I/O.

    Unit identity, sampling independence and provenance are declarations. This
    function verifies neither physical acquisition nor external referenced bytes.
    The estimand is the population median of per-unit medians, not a pooled mean.
    """
    _validate_metadata(dataset)
    independence = dataset["independence"]
    rows = dataset.get("observations")
    if not isinstance(rows, list):
        raise ValueError("observations must be an array")
    identifiers = set()
    conditions: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if not isinstance(row, dict) or set(row) != {
            "observation_id",
            "condition_id",
            "unit_id",
            "status",
            "value_ms",
            "missing_reason",
        }:
            raise ValueError("each observation must match the version 1 fields")
        for field in ("observation_id", "condition_id", "unit_id"):
            _identifier(row.get(field), field)
        observation_id = row["observation_id"]
        if observation_id in identifiers:
            raise ValueError("duplicate observation_id")
        identifiers.add(observation_id)
        if row.get("status") == "observed":
            _latency(row["value_ms"], "value_ms")
            if row["missing_reason"] is not None:
                raise ValueError("observed values cannot have a missing_reason")
        elif row.get("status") in ("skipped", "unavailable", "failed", "not_attempted"):
            if row["value_ms"] is not None:
                raise ValueError("missing observations must have null value_ms")
            _identifier(row["missing_reason"], "missing_reason")
        else:
            raise ValueError("unknown observation status")
        conditions[row["condition_id"]].append(row)
    canonical = json.dumps(dataset, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {
        "schema_version": 1,
        "evidence_class": dataset["evidence_class"],
        "input_canonical_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "source_commit": dataset["source_commit"],
        "protocol_sha256": dataset["protocol_sha256"],
        "environment_sha256": dataset["environment_sha256"],
        "independence": independence,
        "independence_verified": False,
        "measurement_uncertainty_ms": dataset["measurement_uncertainty_ms"],
        "physical_performance_qualified": False,
        "comparative_claims_qualified": False,
        "conditions": [
            _condition_summary(condition, observations, independence)
            for condition, observations in sorted(conditions.items())
        ],
    }
