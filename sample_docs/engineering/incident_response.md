# Incident Response

How we respond when production breaks. The goal is to restore service fast, communicate clearly, and learn from it afterward.

## Severity levels

| Severity | Meaning | Example |
|----------|---------|---------|
| SEV1 | Critical, broad customer impact | Site down, data loss |
| SEV2 | Major feature broken, many users | Checkout failing |
| SEV3 | Limited or degraded impact | Slow page, one region |
| SEV4 | Minor, no customer impact | Cosmetic bug, noisy alert |

When unsure, round up. It's better to over-respond and stand down than to under-respond.

## First steps

1. **Acknowledge** the alert so others know it's being handled.
2. **Declare** an incident in the incident channel with a severity and a one-line description.
3. **Assign an incident commander** (IC). For SEV1 and SEV2 this should be explicit. The IC coordinates; they don't have to fix it themselves.
4. **Open a dedicated channel** for the incident, like `#inc-1234`.

## Roles

- **Incident Commander**: runs the response, makes calls, keeps the timeline.
- **Operations lead**: hands-on investigating and mitigating.
- **Comms lead**: updates stakeholders and, if needed, the status page.

For smaller incidents one person may hold several roles.

## Communication

- Post updates at a steady cadence: every 15 minutes for SEV1, every 30 for SEV2.
- Say what you know, what you're doing, and the next update time.
- For customer-facing impact, update the public status page through the comms lead.
- Keep speculation out of customer-facing messages.

## Mitigate first

Restore service before finding root cause. Roll back, fail over, disable the feature flag, scale up, whatever stops the bleeding. Root cause analysis comes after users are healthy again.

## Resolving and following up

1. Confirm metrics are back to normal and declare the incident resolved.
2. Stand down the response and thank the team.
3. Within a few days, run a blameless post-mortem: timeline, root cause, what went well, and action items with owners.

We don't blame people. We fix systems and processes so the same thing can't bite us twice.
