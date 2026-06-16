# Production Deployment Runbook

The standard procedure for shipping a release to production safely, plus how to roll back if something goes wrong.

## Before you deploy

- Confirm the change is merged to `main` and CI is green.
- Check the release notes and that the version is tagged.
- Make sure no incident or change freeze is in effect.
- Post a heads-up in the team channel with the version and a one-line summary.

## Deploy steps

1. Trigger the deploy pipeline for the target service:
   ```
   acme deploy --service api --env production --version v1.4.2
   ```
2. The pipeline runs migrations, then rolls out to a canary group (about 5% of traffic).
3. Watch the canary dashboard for 10 minutes. Look at error rate, latency p95, and saturation.
4. If the canary is healthy, approve the full rollout in the pipeline.
5. The rollout proceeds in waves. Keep watching the dashboards until it's at 100%.
6. Run the post-deploy smoke tests:
   ```
   acme smoke --env production
   ```
7. Update the deploy channel: version live, smoke passed.

## Database migrations

Migrations run automatically as the first pipeline stage. Always write them to be backward compatible so the old and new code can run side by side during rollout. Avoid dropping columns in the same release that stops using them; split it across two deploys.

## Rollback

If error rate or latency spikes, or smoke tests fail, roll back immediately. Don't debug in production while users are affected.

1. In the pipeline, click **Roll back** to the previous version, or run:
   ```
   acme deploy --service api --env production --rollback
   ```
2. Confirm traffic shifts back and metrics recover.
3. If a migration can't be safely reversed, page the on-call database engineer rather than forcing it.
4. Open an incident if customers were impacted, and capture what happened for the post-mortem.

## After a rollback

Don't retry the same build. Fix the underlying issue, add a test that would have caught it, and run the full deploy process again from the top.
