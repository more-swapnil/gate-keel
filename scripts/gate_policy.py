#!/usr/bin/env python3
"""Human approval gate contract for /deliver."""
from __future__ import annotations

GATES = {
    "T0": {"G1": False, "G2": False, "G3": True},
    "T1": {"G1": True, "G2": False, "G3": True},
    "T2": {"G1": True, "G2": True, "G3": True},
}


def required_gates(tier: str) -> dict[str, bool]:
    try:
        return dict(GATES[tier.upper()])
    except KeyError as exc:
        raise ValueError(f"unknown tier: {tier}") from exc


def record_decision(reply: str | None) -> str:
    """Classify a human chat reply. Agents cannot supply this value."""
    if reply is None or not str(reply).strip():
        return "missing"
    text = str(reply).strip().lower()
    if text in {"approve", "approved", "yes", "lgtm", "g1 approved", "g2 approved", "g3 approved"}:
        return "approved"
    if text in {"reject", "rejected", "no", "deny", "denied"}:
        return "rejected"
    return "missing"


def plan_changed_after_approval(approved_fingerprint: str | None, current_fingerprint: str) -> bool:
    return bool(approved_fingerprint) and approved_fingerprint != current_fingerprint


def may_start_implementation(tier: str, decisions: dict[str, str], plan_stale: bool = False) -> bool:
    needed = required_gates(tier)
    if plan_stale:
        return False
    if needed["G1"] and decisions.get("G1") != "approved":
        return False
    if needed["G2"] and decisions.get("G2") != "approved":
        return False
    return True


def may_merge(
    tier: str,
    decisions: dict[str, str],
    *,
    verification_passed: bool,
    plan_stale: bool = False,
) -> bool:
    if not verification_passed or plan_stale:
        return False
    if not may_start_implementation(tier, decisions, plan_stale=False):
        return False
    if required_gates(tier)["G3"] and decisions.get("G3") != "approved":
        return False
    return True
