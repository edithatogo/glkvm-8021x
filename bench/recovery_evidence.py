"""Assess reported recovery evidence offline; never award physical qualification."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

# These are the three service observations in the legacy Tier A report schema.
# They are not a cross-vendor firmware compatibility contract.
_REQUIRED_SERVICES = ("gl_pion", "janus", "kvmd_media")

_PHYSICAL_SCENARIOS = frozenset(
    {
        "ordinary_human_access",
        "lease_expiry",
        "restart",
        "installation",
        "upgrade",
        "rollback",
        "removal",
        "approved_recovery",
    }
)
_HISTORICAL_FAILURE = {
    "source_commit": "2f240f0a5632e7ff84ad66d0aae8486571e841dd",
    "path": "bench/baselines/rm1v2-tier-a.json",
    "git_blob": "afb24c3c1bed93ffc5f1f5b7438ffef87f92e7eb",
}


def classify_recovery(tier_a: dict[str, Any]) -> str:
    """Return a report-level disposition, not a physical acceptance decision."""
    services = tier_a.get("restore_services")
    restored = tier_a.get("restored_human")
    if restored is False:
        return "reported_failure"
    if not isinstance(services, dict):
        return "incomplete"
    if any(value is False for value in services.values()):
        return "reported_failure"
    if restored is True and all(services.get(name) is True for name in _REQUIRED_SERVICES):
        return "reported_restoration_unverified"
    return "incomplete"


def _digest(value: Any, length: int = 64) -> bool:
    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{length}}}", value) is not None


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _utc_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.endswith("Z"):
        return False
    try:
        return datetime.fromisoformat(value).utcoffset() == timedelta(0)
    except ValueError:
        return False


def _observation_issues(
    observation: dict[str, Any], services: list[str], human_field: str, *, lifecycle: bool
) -> list[str]:
    issues = []
    if not _utc_timestamp(observation.get("observed_at_utc")):
        issues.append("UTC observation timestamp missing or invalid")
    if not _digest(observation.get("evidence_digest")):
        issues.append("original evidence digest missing or invalid")
    flags = (human_field, "stable_safe_state", "configuration_policy_satisfied")
    issues.extend(
        f"{flag} is not explicitly true"
        for flag in (flags if lifecycle else flags[:1])
        if observation.get(flag) is not True
    )
    health = observation.get("expected_service_health")
    if (
        not isinstance(health, dict)
        or not services
        or set(health) != set(services)
        or any(value is not True for value in health.values())
    ):
        issues.append("exact expected service observations missing or not all true")
    return issues


def _reported_failure(observation: dict[str, Any]) -> bool:
    flags = (
        "human_interface_available",
        "independent_human_interface_observation",
        "stable_safe_state",
        "configuration_policy_satisfied",
    )
    health = observation.get("expected_service_health")
    return (
        observation.get("result") == "fail"
        or any(observation.get(key) is False for key in flags)
        or (isinstance(health, dict) and any(value is False for value in health.values()))
    )


def _identity_issues(scope: dict[str, Any]) -> list[str]:
    issues = [
        f"scope.{key} missing"
        for key in ("model", "firmware_version", "approved_lab_window")
        if not _text(scope.get(key))
    ]
    issues.extend(
        f"scope.{key} missing or invalid"
        for key, length in (("tested_source_commit", 40), ("tested_artifact_digest", 64))
        if not _digest(scope.get(key), length)
    )
    if not _digest(scope.get("firmware_digest")) and not (
        scope.get("firmware_digest") is None
        and _text(scope.get("firmware_digest_unavailable_reason"))
    ):
        issues.append("firmware digest or explicit unavailability reason required")
    return issues


def assess_physical_recovery(record: Any) -> dict[str, Any]:
    """Validate declared intake only; witness statements and digests require human review.

    A complete record is still unverified. This function does not open evidence,
    authenticate an observer, operate a device or change acceptance state.
    """
    result: dict[str, Any] = {
        "disposition": "invalid",
        "issues": [],
        "reported_failed_scenarios": [],
        "physical_qualification": "not_established",
        "support_promotion": "held",
    }
    issues = result["issues"]
    if not isinstance(record, dict) or any(
        not isinstance(record.get(key), dict)
        for key in ("scope", "current_condition", "acceptance")
    ):
        issues.append("record, scope, current_condition and acceptance must be objects")
        return result
    scope = record["scope"]
    acceptance = record["acceptance"]
    observations = record.get("observations")
    if (
        type(record.get("schema_version")) is not int
        or record["schema_version"] != 2
        or record.get("record_type") != "q04_physical_recovery_observation"
        or record.get("evidence_class") != "physical"
        or record.get("state") not in ("not_executed", "observed")
        or record.get("historical_failure_ref") != _HISTORICAL_FAILURE
    ):
        issues.append("schema, evidence class, state or historical failure binding invalid")
        return result
    if (
        acceptance.get("historical_failure_retained") is not True
        or acceptance.get("physical_repeat_passed") is not False
        or acceptance.get("independent_review") != "not_established"
        or acceptance.get("support_promotion") != "held"
    ):
        issues.append("intake cannot remove historical failure or self-award acceptance")
        return result
    if not isinstance(observations, list) or any(not isinstance(x, dict) for x in observations):
        issues.append("observations must be an array of objects")
        return result
    scenarios = [item.get("scenario") for item in observations]
    if (
        any(not isinstance(name, str) for name in scenarios)
        or len(scenarios) != len(_PHYSICAL_SCENARIOS)
        or set(scenarios) != _PHYSICAL_SCENARIOS
        or any(
            item.get("result") not in ("not_executed", "pass", "fail", "skipped", "unavailable")
            for item in observations
        )
    ):
        issues.append("required scenarios must occur once with a recognised result")
        return result
    issues.extend(_identity_issues(scope))
    if scope.get("independent_human_access_confirmed") is not True:
        issues.append("independent human access prerequisite not confirmed")
    services = scope.get("expected_services")
    if (
        not isinstance(services, list)
        or not services
        or any(not _text(name) for name in services)
        or len(services) != len(set(services))
    ):
        issues.append("expected services must be a nonempty list of unique names")
        services = []
    current = record["current_condition"]
    issues.extend(
        f"current_condition: {issue}"
        for issue in _observation_issues(
            current, services, "human_interface_available", lifecycle=False
        )
    )
    failures = result["reported_failed_scenarios"]
    if _reported_failure(current):
        failures.append("current_condition")
    witnessed = True
    for observation in observations:
        name = observation["scenario"]
        if _reported_failure(observation):
            failures.append(name)
        if observation["result"] == "pass" and observation.get("missing_reason") is not None:
            issues.append(f"{name}: passed observation cannot have a missing reason")
        if observation["result"] != "pass":
            issues.append(f"{name}: observation not reported passed")
            if observation["result"] != "fail" and not _text(observation.get("missing_reason")):
                issues.append(f"{name}: missing observation reason required")
        issues.extend(
            f"{name}: {issue}"
            for issue in _observation_issues(
                observation, services, "independent_human_interface_observation", lifecycle=True
            )
        )
        witnessed = (
            witnessed
            and observation.get("reviewed_by_independent_observer") is True
            and _digest(observation.get("independent_observation_digest"))
        )
    if record["state"] != "observed":
        issues.append("record is not an observed intake")
    if failures:
        result["disposition"] = "reported_failure"
    elif issues:
        result["disposition"] = "incomplete"
    elif witnessed:
        result["disposition"] = "reported_independent_observations"
    else:
        result["disposition"] = "reported_restoration_unverified"
    return result


def _unique_json_members(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def _reject_json_constant(_value: str) -> None:
    raise ValueError("non-finite JSON constant")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        record = json.loads(
            args.receipt.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_members,
            parse_constant=_reject_json_constant,
        )
    except (OSError, ValueError):
        sys.stderr.write("Cannot read a UTF-8 JSON receipt.\n")
        return 2
    result = assess_physical_recovery(record)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return (
        0
        if result["disposition"]
        in ("reported_independent_observations", "reported_restoration_unverified")
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
