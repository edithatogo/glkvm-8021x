"""Stdlib-only JSON-schema subset validator and contract schemas for tool outputs."""

from __future__ import annotations

import re
from typing import Any

_TYPES: dict[str, tuple[type, ...]] = {
    "string": (str,),
    "boolean": (bool,),
    "integer": (int,),
    "number": (int, float),
    "object": (dict,),
    "array": (list,),
    "null": (type(None),),
}


def _type_ok(value: Any, name: str) -> bool:
    if name in ("integer", "number") and isinstance(value, bool):
        return False
    return isinstance(value, _TYPES[name])


def validate(instance: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """Return a list of violation messages (empty means valid)."""
    errors: list[str] = []
    types = schema.get("type")
    if types is not None:
        names = [types] if isinstance(types, str) else list(types)
        if not any(_type_ok(instance, n) for n in names):
            return [f"{path}: expected {names}, got {type(instance).__name__}"]
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in {schema['enum']!r}")
    if (
        isinstance(instance, str)
        and "pattern" in schema
        and not re.fullmatch(schema["pattern"], instance)
    ):
        errors.append(f"{path}: does not match {schema['pattern']!r}")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    if isinstance(instance, dict):
        props = schema.get("properties", {})
        errors.extend(
            f"{path}.{key}: required property missing"
            for key in schema.get("required", [])
            if key not in instance
        )
        for key, sub in props.items():
            if key in instance:
                errors.extend(validate(instance[key], sub, f"{path}.{key}"))
        if schema.get("additionalProperties") is False:
            errors.extend(
                f"{path}.{key}: unexpected property" for key in instance if key not in props
            )
    if isinstance(instance, list) and "items" in schema:
        for idx, item in enumerate(instance):
            errors.extend(validate(item, schema["items"], f"{path}[{idx}]"))
    return errors


HEX64 = {"type": "string", "pattern": r"[0-9a-f]{64}"}
RATE = {"type": ["number", "null"], "minimum": 0, "maximum": 1}

LAYER_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["layer", "label", "status", "source", "metrics", "sota_targets"],
    "properties": {
        "layer": {"type": "string", "pattern": r"L[1-5]_[a-z_]+"},
        "label": {"type": "string"},
        "status": {"enum": ["measured", "partial", "unmeasured"]},
        "source": {"enum": ["mock", "hardware"]},
        "metrics": {"type": "object"},
        "sota_targets": {"type": "object"},
    },
}

REPORT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["schema_version", "timestamp_utc", "source", "mock", "baseline_metadata"],
    "properties": {
        "schema_version": {"const": 1},
        "timestamp_utc": {"type": "string"},
        "source": {"enum": ["mock", "hardware"]},
        "mock": {"type": "boolean"},
        "baseline_metadata": {
            "type": "object",
            "required": ["device", "firmware_version", "codec", "resolution", "network_mode"],
        },
        "layered": {
            "type": ["object", "null"],
            "properties": {
                "composite_weighting": {"const": False},
                "layers": {"type": "array", "items": LAYER_SCHEMA},
            },
        },
        "sota_eval": {
            "type": ["object", "null"],
            "properties": {
                "policy_preemption": {
                    "type": "object",
                    "properties": {
                        "unauthorized_block_rate": RATE,
                        "stuck_keys_after_abort": {"type": ["integer", "null"], "minimum": 0},
                    },
                },
                "false_recovery": {
                    "type": "object",
                    "properties": {
                        "false_positive_atx_reboot_rate": RATE,
                        "true_panic_detection_recall": RATE,
                        "signal_classification_accuracy": RATE,
                    },
                },
            },
        },
    },
}

BUNDLE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["byte_size", "max_bytes", "count", "events"],
    "additionalProperties": False,
    "properties": {
        "byte_size": {"type": "integer", "minimum": 0},
        "max_bytes": {"type": "integer", "minimum": 0, "maximum": 2 * 1024 * 1024},
        "count": {"type": "integer", "minimum": 0},
        "events": {"type": "array", "items": {"type": "object"}},
    },
}

AUDIT_ENTRY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["ts_epoch_ms", "action", "ok", "prev_hash", "entry_hash"],
    "properties": {
        "ts_epoch_ms": {"type": "integer", "minimum": 0},
        "action": {"type": "string"},
        "ok": {"type": "boolean"},
        "prev_hash": HEX64,
        "entry_hash": HEX64,
    },
}

RECEIPT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": [
        "ok",
        "pre_hash",
        "post_hash",
        "diff_pct",
        "signal_state",
        "capture_gen",
        "retries",
    ],
    "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean"},
        "pre_hash": {"type": ["string", "null"]},
        "post_hash": {"type": ["string", "null"]},
        "diff_pct": {"type": "number", "minimum": 0, "maximum": 100},
        "signal_state": {
            "enum": ["no-cable", "no-signal", "unsupported-mode", "active-signal", "unknown"]
        },
        "capture_gen": {"type": "integer", "minimum": 0},
        "retries": {"type": "integer", "minimum": 0},
    },
}
