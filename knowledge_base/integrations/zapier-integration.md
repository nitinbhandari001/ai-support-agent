# Zapier Integration

Connect FlowSync to 5,000+ apps through Zapier without writing code.

## Setting Up the FlowSync Zapier App

1. Log in to [zapier.com](https://zapier.com)
2. Create a new Zap
3. Search for **FlowSync** in the app picker
4. Click **Connect FlowSync**
5. Enter your FlowSync API key (find it in **Settings → API Keys**)
6. Zapier verifies the connection

## Available Triggers (FlowSync → Zapier)

| Trigger | Description |
|---------|-------------|
| Workflow Run Completed | Fires when any workflow finishes |
| Workflow Run Failed | Fires when a workflow errors |
| New Ticket Created | Fires when a support ticket is created |

## Available Actions (Zapier → FlowSync)

| Action | Description |
|--------|-------------|
| Trigger Workflow | Runs a specific workflow with custom input |
| Create Record | Adds data to a FlowSync data store |
| Update Workflow Status | Enable/disable a workflow |

## Example: New HubSpot Contact → FlowSync Workflow

1. **Trigger**: HubSpot — New Contact
2. **Action**: FlowSync — Trigger Workflow
   - Workflow: "New Lead Onboarding"
   - Input: `{"name": "{{contact_name}}", "email": "{{contact_email}}"}`

## Zapier vs Native FlowSync Integrations

| Feature | Native Integration | Zapier |
|---------|-------------------|--------|
| Speed | Real-time | Near real-time (1-15 min polling) |
| Cost | Included in plan | Requires Zapier subscription |
| Data volume | Higher limits | Zapier task limits apply |
| Setup | In FlowSync UI | In Zapier UI |

For high-volume or latency-sensitive workflows, use native integrations or the FlowSync API directly.

## Related Articles
- [API Overview](api-overview.md)
- [Webhook Setup](webhook-setup.md)
- [API Rate Limits](api-rate-limits.md)
