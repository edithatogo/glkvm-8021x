"""Classify legacy Tier A observations without awarding physical qualification."""

from __future__ import annotations

from typing import Any

# These are the three service observations in the legacy Tier A report schema.
# They are not a cross-vendor firmware compatibility contract.
_REQUIRED_SERVICES = ("gl_pion", "janus", "kvmd_media")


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
