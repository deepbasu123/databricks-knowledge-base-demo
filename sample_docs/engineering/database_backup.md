# Database Backup and Restore

How our production databases are backed up, how to verify backups, and how to restore when you need to.

## Backup schedule

Production databases are backed up automatically. We use a layered approach so we can recover from both small mistakes and large failures.

| Type | Frequency | Retention |
|------|-----------|-----------|
| Full snapshot | Daily | 35 days |
| Incremental | Hourly | 7 days |
| Transaction log | Continuous | 7 days |

Continuous log archiving gives us point-in-time recovery, so we can restore to a specific moment rather than only to the last snapshot.

## Where backups live

Backups are written to a separate storage account in a different region from the primary database. They're encrypted at rest. Access is restricted to the database team and audited.

## Verifying backups

A backup you can't restore isn't a backup. We test restores on a schedule:

- An automated job restores the latest snapshot into an isolated environment weekly and runs integrity checks.
- The results are posted to the database channel.
- A failed verification pages the database on-call.

## Restoring

Restoring production data is a careful operation. Always involve the database on-call.

1. Declare what you're restoring and why, ideally in an incident channel.
2. Identify the target recovery point (a snapshot, or a timestamp for point-in-time).
3. Restore into a **new** instance first, never directly over production:
   ```
   acme db restore --source prod-main --point-in-time "2026-06-15T14:30:00Z" --target prod-main-restore
   ```
4. Validate the restored data: row counts, recent records, integrity checks.
5. Cut over to the restored instance only after validation passes, then update connection settings.

## Guardrails

- Never run a restore over a live primary.
- Double-check the timestamp and timezone for point-in-time restores.
- Large restores take time; communicate an ETA and keep stakeholders updated.
- Capture every restore in the incident timeline for the post-mortem.

If you're unsure about any step, stop and page the database team. A slow correct restore beats a fast wrong one.
