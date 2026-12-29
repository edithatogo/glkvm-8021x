"""Map consumer policy to the pinned upstream offline native-profile verifier.

The caller supplies trusted context, registry, digest, builder policy and time
window separately from evidence bytes. The upstream verdict retains every
publication, execution, inventory-completeness and support hold.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from native_release_evidence import required_targets, validate_context
from native_release_profile import verify_aggregate_contract

if TYPE_CHECKING:
    from datetime import datetime


def verify_candidate(
    raw: bytes,
    *,
    target_inputs: dict[str, dict[str, Any]],
    registry: dict[str, Any],
    context: dict[str, str],
    expected_digest: str,
    trusted_builder_ids: list[str] | tuple[str, ...] | set[str],
    not_before: datetime,
    now: datetime,
) -> dict[str, Any]:
    """Verify supplied bytes using caller-owned targets; preserve upstream errors and holds."""
    validate_context(context)
    expected_context = {
        "source": {key: context[key] for key in ("repository", "commit", "tag")},
        "run": {"id": int(context["run_id"]), "attempt": int(context["run_attempt"])},
        "required_targets": required_targets(registry),
    }
    return verify_aggregate_contract(
        raw,
        target_inputs=target_inputs,
        expected_digest=expected_digest,
        expected_context=expected_context,
        trusted_builder_ids=trusted_builder_ids,
        not_before=not_before,
        now=now,
    )
