# Login Problems

## Can't Log In

### Wrong password
Click **Forgot password?** on the login page and follow the reset instructions. See [Password Reset](../account/password-reset.md).

### Account locked
After 5 failed attempts, accounts are locked for 30 minutes. Wait and try again, or use the password reset flow.

### Email not recognised
- Try alternative email addresses you might have used to sign up
- Contact support@flowsync.io to look up your account

## Two-Factor Authentication Issues

### Lost authenticator app
Use a recovery code from when you set up 2FA. If you don't have recovery codes, email security@flowsync.io for identity verification.

### Code not accepted
- Ensure your phone's clock is accurate (2FA codes are time-based)
- Try entering the code immediately after it refreshes (codes are valid for 30 seconds)
- Sync your device's clock: **Settings → Date & Time → Sync automatically**

## SSO / Enterprise Login Issues

### "No account found" after SSO
Your IT admin needs to provision your FlowSync account in your identity provider (Okta/Azure AD). Contact your IT team.

### SSO redirect loop
1. Clear your browser cookies for `app.flowsync.io`
2. Try in an incognito/private window
3. Contact your IT admin to check the SSO configuration

## Browser Issues

Some login problems are browser-specific:

1. **Clear cache and cookies** for `app.flowsync.io`
2. **Try incognito mode** to rule out extension conflicts
3. **Try a different browser** (Chrome, Firefox, Edge, Safari)
4. **Disable VPN** temporarily — some VPNs block authentication requests
5. **Enable third-party cookies** — required for some authentication flows

## Still Stuck?

Contact support@flowsync.io with:
- Your account email
- Browser and OS version
- Screenshot of any error message
- Steps you've already tried

## Related Articles
- [Password Reset](../account/password-reset.md)
- [Two-Factor Authentication](../account/two-factor-auth.md)
- [Common Errors](common-errors.md)
