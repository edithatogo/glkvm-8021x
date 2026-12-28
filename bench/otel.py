"""Default-off optional syslog / OpenTelemetry (OTLP/JSON) telemetry hooks (#12)."""

from __future__ import annotations

import time
from typing import Any

VALID_MODES = ("off", "syslog", "otlp")


def format_syslog_rfc5424(app: str, message: str, *, severity: int = 6) -> str:
    """Format an RFC 5424 syslog line (facility 16 / local0)."""
    pri = 16 * 8 + severity
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return f"<{pri}>1 {ts} - {app} - - - {message}"


def build_otlp_payload(service: str, metrics: dict[str, Any]) -> dict[str, Any]:
    """Build an OTLP/JSON-compatible metrics envelope without performing network I/O."""
    now_ns = str(int(time.time() * 1_000_000_000))
    data_points = [
        {"key": str(k), "value": v, "timeUnixNano": now_ns}
        for k, v in sorted(metrics.items())
        if isinstance(v, (int, float))
    ]
    return {
        "resourceMetrics": [
            {
                "resource": {
                    "attributes": [{"key": "service.name", "value": {"stringValue": service}}]
                },
                "scopeMetrics": [{"metrics": data_points}],
            }
        ]
    }


def emit_event(mode: str, app: str, payload: dict[str, Any]) -> str | dict[str, Any] | None:
    """Return formatted telemetry only when enabled; strictly no-op when mode == 'off'."""
    if mode not in VALID_MODES:
        raise ValueError(f"unsupported telemetry mode: {mode}")
    if mode == "off":
        return None
    if mode == "syslog":
        summary = " ".join(f"{k}={v}" for k, v in sorted(payload.items()))
        return format_syslog_rfc5424(app, summary)
    return build_otlp_payload(app, payload)
