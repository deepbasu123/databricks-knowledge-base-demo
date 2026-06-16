# On-Call Guide

What it means to be on call at Acme, what's expected, and how escalation works.

## The rotation

Each engineering team runs a weekly on-call rotation. You're the first responder for your team's services during your shift, which runs from one handoff meeting to the next. The schedule lives in the paging tool, and you can swap shifts with a teammate as long as you both confirm it there.

## What's expected

- Acknowledge pages within 5 minutes during your shift.
- Keep your phone charged, reachable, and able to receive pages.
- Have a working laptop and VPN access wherever you are.
- Don't travel somewhere without connectivity during a shift; swap first.

Being on call doesn't mean staring at dashboards all day. Do your normal work, but stay reachable and ready to drop it if you're paged.

## When you get paged

1. Acknowledge the page so it doesn't escalate.
2. Open the linked alert and check the runbook attached to it.
3. Assess impact and severity. If customers are affected, declare an incident.
4. Mitigate first, investigate after.
5. If you're stuck or it's growing, escalate. Asking for help is the right call, not a failure.

## Escalation path

If you can't resolve or acknowledge a page, it escalates automatically:

1. Primary on-call (you)
2. Secondary on-call for your team
3. Team lead / engineering manager
4. The relevant subject-matter owner or another team's on-call

For database, networking, or security issues outside your area, page that team's on-call directly rather than guessing.

## Handoff

At the end of your shift, run a short handoff with the next person:

- Anything still open or being watched
- Recent deploys or changes
- Noisy alerts to be aware of
- Action items you didn't get to

## After a rough shift

If you were up at night, take the time back. Log any toil or bad alerts so the team can fix the underlying cause. A good rotation gets quieter over time because we kill the noise.
