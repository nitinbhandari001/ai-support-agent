# Account Settings

## Accessing Settings

Go to the top-right avatar menu → **Settings**, or navigate directly to [app.flowsync.io/settings](https://app.flowsync.io/settings).

## Profile Settings

- **Display Name**: Your name shown in the app and notifications
- **Email**: Your login email — changing this requires verification
- **Avatar**: Upload a profile picture (PNG/JPG, max 2MB)
- **Timezone**: Used for scheduling triggers and run history timestamps
- **Language**: Interface language (English, Spanish, French, German, Japanese)

## Notification Preferences

Control when FlowSync emails or Slacks you:

| Event | Email | Slack |
|-------|-------|-------|
| Workflow error | ✓ | Optional |
| Run limit warning | ✓ | — |
| New team member | ✓ | — |
| Weekly summary | Optional | — |

Configure under **Settings → Notifications**.

## Team Management

On Starter and above, you can invite team members:
1. Go to **Settings → Team**
2. Click **Invite Member**
3. Enter their email and choose a role:
   - **Admin**: Full access including billing
   - **Editor**: Create and edit workflows
   - **Viewer**: View workflows and run history only
4. They'll receive an invitation email

## API Keys

Generate API keys for programmatic access:
1. Go to **Settings → API Keys**
2. Click **Generate New Key**
3. Name the key (e.g., "CI/CD pipeline")
4. Copy and store it securely — it won't be shown again

See [API Overview](../integrations/api-overview.md) for usage details.

## Data and Privacy

- **Data export**: Download all your workflow data as JSON from **Settings → Data → Export**
- **Data deletion**: Request full account deletion from **Settings → Data → Delete Account**

## Related Articles
- [Getting Started](getting-started.md)
- [Password Reset](password-reset.md)
- [Two-Factor Authentication](two-factor-auth.md)
