# Slack Integration

Connect FlowSync to Slack to send messages, create channels, and trigger workflows from Slack events.

## Connecting Slack

1. Go to **Integrations → Slack**
2. Click **Connect Slack**
3. Authorise FlowSync in your Slack workspace
4. Select the default channel for notifications
5. Click **Allow**

You'll see Slack listed as **Connected** with your workspace name.

## Sending Slack Messages (Action)

Use the **Send Slack Message** action in any workflow:

**Required fields:**
- **Channel**: `#general` or a channel ID
- **Message**: Text or template (supports `{{variable}}` syntax)

**Optional fields:**
- **Username**: Custom sender name (default: FlowSync)
- **Icon**: Emoji or image URL
- **Attachments**: Structured Slack message blocks (JSON)

**Example message with variables:**
```
New signup: {{trigger.body.name}} joined from {{trigger.body.country}}
```

## Triggering Workflows from Slack

Use the **Slack Event** trigger to start workflows:

Supported events:
- New message in channel
- Message containing keyword
- App mention (`@FlowSync`)
- Slash command (e.g., `/flowsync status`)

## Slack Slash Commands

After connecting, users can run:
```
/flowsync run <workflow-name>
/flowsync status
/flowsync help
```

Enable slash commands in your workflow's Slack trigger settings.

## Disconnecting Slack

1. Go to **Integrations → Slack**
2. Click **Disconnect**
3. Existing workflows using Slack will show a configuration error — update or disable them

## Troubleshooting

**"channel_not_found" error**: Ensure the FlowSync app is invited to the channel:
```
/invite @FlowSync
```

**Messages not sending**: Check that your Slack token has `chat:write` scope. Reconnect if needed.

## Related Articles
- [Webhook Setup](webhook-setup.md)
- [API Overview](api-overview.md)
- [Common Errors](../troubleshooting/common-errors.md)
