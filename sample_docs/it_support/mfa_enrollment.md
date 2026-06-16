# Enrolling in Multi-Factor Authentication

Multi-factor authentication (MFA) adds a second check on top of your password. It's required for all Acme accounts.

## Why we require it

A password alone isn't enough anymore. Most account takeovers start with a stolen or phished password. MFA means that even if someone gets your password, they still can't log in without your second factor.

## Choosing a method

You can enroll more than one method, and we recommend at least two so you have a backup. In order of preference:

1. **Security key** (hardware, e.g. FIDO2) — most phishing-resistant.
2. **Authenticator app push** — approve a prompt on your phone.
3. **Authenticator app code** — type a 6-digit time-based code.
4. **SMS code** — least secure; use only as a fallback.

## Enrollment steps

1. Sign in at `https://sso.acme.internal/security`.
2. Select **Add a method**.
3. Pick your method and follow the prompts:
   - For an app, scan the QR code with your authenticator.
   - For a security key, insert it and tap when prompted.
4. Confirm the test prompt to finish.
5. Add a second method as backup.

## Backup codes

After enrolling, download your one-time backup codes and store them somewhere safe, like your password manager. Each code works once and gets you in if your phone or key isn't available.

## Replacing a lost device

If you lose an enrolled device:

- Use a backup method or backup code to sign in, then remove the lost device from your security settings.
- If you can't get in at all, contact the IT Service Desk to verify your identity and reset MFA.

## Tips

- Keep your authenticator app updated.
- Don't approve a push you didn't trigger. If you get an unexpected prompt, deny it and change your password.
- Set up a new device *before* retiring an old phone.
