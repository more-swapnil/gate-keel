# Workflow

## Tiers and gates

| Tier | Use for | G1 | G2 | G3 |
| --- | --- | --- | --- | --- |
| T0 | Small isolated change | Not required | Not required | Required before merge |
| T1 | Normal feature or bug | Required | Not required | Required |
| T2 | High-risk change | Required | Required | Required |

- G1 approves requirements and design.
- G2 approves the high-risk implementation plan.
- G3 approves final verified changes for merge.

Agents never approve their own work. Agents never merge.

## Order

1. `/deliver` classifies the tier.
2. T1 and T2 stop for G1. T2 also stops for G2.
3. Implementation, review, and verification run in that order.
4. G3 is required before merge.

Default review owner is `ponytail-review`. `code-review` runs only if the human asks.

T0 uses the current working tree unless isolation is required.
