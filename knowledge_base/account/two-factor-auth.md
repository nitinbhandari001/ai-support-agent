# Two-Factor Authentication (2FA)

Two-factor authentication adds an extra layer of security to your FlowSync account.

## Enabling 2FA

1. Go to **Settings → Security → Two-Factor Authentication**
2. Click **Enable 2FA**
3. Choose your method:
   - **Authenticator App** (recommended) — Google Authenticator, Authy, 1Password
   - **SMS** — text message to your phone number
4. Follow the setup steps for your chosen method
5. Enter the 6-digit code to confirm setup
6. **Save your recovery codes** — store them somewhere safe

## Using an Authenticator App

1. Open your authenticator app
2. Scan the QR code shown in FlowSync
3. Enter the 6-digit code displayed in the app
4. Click **Verify**

The code refreshes every 30 seconds. Make sure your device clock is accurate.

## Recovery Codes

When you enable 2FA, FlowSync generates 10 single-use recovery codes. Use these if you lose access to your authenticator app.

- Each code can only be used once
- Store them in a password manager or printed in a secure location
- Regenerate codes anytime from **Settings → Security → Recovery Codes**

## Disabling 2FA

1. Go to **Settings → Security → Two-Factor Authentication**
2. Click **Disable 2FA**
3. Confirm with your current 2FA code or a recovery code

## Lost Access to Your 2FA Device

If you've lost your authenticator and don't have recovery codes:
1. Email security@flowsync.io from your account email
2. Provide account verification (company name, billing email, last invoice amount)
3. Our team will verify your identity and disable 2FA within 24 hours

## Enterprise SSO

Enterprise plans support SAML-based SSO. When SSO is enabled, 2FA is managed by your identity provider (Okta, Azure AD, etc.).

## Related Articles
- [Password Reset](password-reset.md)
- [Account Settings](account-settings.md)
- [Login Problems](../troubleshooting/login-problems.md)
