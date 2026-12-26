#!/usr/bin/env python3
"""Decide whether /deliver should isolate work in a git worktree."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorktreeDecision:
    use_worktree: bool
    reason: str


def decide_worktree(
    tier: str,
    *,
    dirty: bool = False,
    concurrent_agent: bool = False,
    shared_or_risky: bool = False,
    isolation_needed: bool = False,
    worktree_practical: bool = True,
) -> WorktreeDecision:
    """Return the worktree decision for a delivery tier.

    T0 defaults to the current working tree. T1 recommends a worktree.
    T2 requires a worktree where practical. Isolation triggers always win.
    Existing user changes are never a reason to overwrite the tree.
    """
    tier = tier.upper()
    if tier not in {"T0", "T1", "T2"}:
        raise ValueError(f"unknown tier: {tier}")

    isolation_reasons = []
    if dirty:
        isolation_reasons.append("working tree is dirty")
    if concurrent_agent:
        isolation_reasons.append("another agent is working concurrently")
    if shared_or_risky:
        isolation_reasons.append("change affects shared or risky files")
    if isolation_needed:
        isolation_reasons.append("isolation is necessary to protect existing work")

    if isolation_reasons:
        if not worktree_practical:
            return WorktreeDecision(
                False,
                "isolation needed but a worktree is not practical; stop and ask: "
                + "; ".join(isolation_reasons),
            )
        return WorktreeDecision(True, "use a worktree: " + "; ".join(isolation_reasons))

    if tier == "T0":
        return WorktreeDecision(False, "T0 default: use the current working tree")
    if tier == "T1":
        if worktree_practical:
            return WorktreeDecision(True, "T1 default: worktree recommended")
        return WorktreeDecision(False, "T1 worktree not practical; use a feature branch in the current checkout")
    if worktree_practical:
        return WorktreeDecision(True, "T2 default: worktree required where practical")
    return WorktreeDecision(False, "T2 worktree not practical; stop and ask before editing the current checkout")


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Print the Gate-Keel worktree decision")
    parser.add_argument("--tier", required=True)
    parser.add_argument("--dirty", action="store_true")
    parser.add_argument("--concurrent-agent", action="store_true")
    parser.add_argument("--shared-or-risky", action="store_true")
    parser.add_argument("--isolation-needed", action="store_true")
    parser.add_argument("--worktree-impractical", action="store_true")
    args = parser.parse_args()
    decision = decide_worktree(
        args.tier,
        dirty=args.dirty,
        concurrent_agent=args.concurrent_agent,
        shared_or_risky=args.shared_or_risky,
        isolation_needed=args.isolation_needed,
        worktree_practical=not args.worktree_impractical,
    )
    print(json.dumps({"use_worktree": decision.use_worktree, "reason": decision.reason}))
