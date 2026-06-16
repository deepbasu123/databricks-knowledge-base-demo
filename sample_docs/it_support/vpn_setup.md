# Connecting to the Acme VPN

This guide walks you through setting up VPN access so you can reach internal Acme systems from outside the office.

## Who needs the VPN

You need the VPN whenever you're working off the corporate network and need to reach internal tools like the build servers, the staging environment, or anything hosted at `*.acme.internal`. If you're only using cloud apps that are reachable from the public internet, you usually don't.

## Supported clients

| Platform | Client | Notes |
|----------|--------|-------|
| macOS | AcmeConnect 4.x | Recommended; auto-updates |
| Windows | AcmeConnect 4.x | Install from Software Center |
| Linux | OpenVPN CLI | Config available on request |
| iOS / Android | AcmeConnect Mobile | App store, internal distribution |

## Setup steps

1. Download AcmeConnect from the self-service portal at `https://portal.acme.internal/software`.
2. Install it and launch the client.
3. In the **Server** field, enter `vpn.acme.internal`.
4. Sign in with your SSO credentials. You'll be prompted for MFA.
5. Once the status shows **Connected**, you're on the internal network.

## Split tunneling

By default we use split tunneling, which means only traffic bound for internal ranges goes through the VPN. Your regular web browsing stays on your local connection. This keeps things fast and avoids overloading the gateway.

## Troubleshooting

- **Stuck on "Authenticating"**: Confirm your MFA device is reachable and your clock is accurate. A drifted clock breaks time-based codes.
- **Connects but can't reach internal hosts**: Flush your DNS cache and reconnect. On macOS run `sudo dscacheutil -flushcache`.
- **Frequent drops**: Switch from Wi-Fi to wired if you can, or pick the nearest regional gateway in client settings.
- **Client won't update**: Uninstall and reinstall the latest build from the portal.

If none of that helps, open a ticket with the IT Service Desk and include the connection log from **Help > Export Logs**. Most issues resolve within one business day.
