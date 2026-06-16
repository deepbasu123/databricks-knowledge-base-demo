# Connecting to Office Printers

Acme uses shared follow-me printing in all offices. You send a job once, then release it at any printer by tapping your badge. This guide covers setup on your laptop and printing from your phone.

## How follow-me printing works

When you print, the job is held in a secure queue instead of going straight to one machine. You walk up to any Acme printer, tap your badge, and your waiting jobs print there. Nothing prints until you're standing at the device, so documents don't pile up uncollected.

## Setting up on your laptop

1. Make sure you're on the office network or connected to the VPN.
2. Open the self-service portal at `https://portal.acme.internal/printing`.
3. Click **Add the AcmePrint queue**. This installs a single printer called `AcmePrint`.
4. Print to `AcmePrint` from any app.
5. Walk to a printer and tap your badge to release the job.

You only need one queue. Don't add individual printers by IP; the follow-me queue handles routing.

## Mobile printing

To print from a phone or tablet:

1. Email your attachment to `print@acme.internal` from your work email.
2. You'll get a confirmation reply when the job is queued.
3. Release it at any printer with your badge, same as desktop jobs.

## Defaults and options

- Default is black and white, double-sided, to cut waste.
- Choose color or single-sided in the print dialog when you need it.
- Unreleased jobs are deleted from the queue after 24 hours.

## Troubleshooting

- **Badge tap does nothing**: Your badge may not be linked to your account. Tap it, then enter your employee ID once to pair it.
- **Job not showing at the printer**: Confirm you printed to `AcmePrint` and not a saved local printer.
- **Printer reports an error**: Try a different nearby printer and report the broken one through the portal.

For hardware faults or persistent issues, open a ticket with the printer's location and asset tag.
