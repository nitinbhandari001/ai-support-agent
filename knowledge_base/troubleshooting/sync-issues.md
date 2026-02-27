# Sync Issues

## Workflow Not Triggering

### Trigger not firing
1. Confirm the workflow is **Active** (green toggle in the Workflows list)
2. Check the trigger configuration — is the event type correct?
3. Check your integration is still connected (**Integrations** → verify status)
4. Look at **Run History** — the run may have started but failed silently

### Polling trigger delay
Some triggers use polling (check every N minutes) rather than real-time webhooks:
- Free plan: polls every 15 minutes
- Starter: every 5 minutes
- Pro: every 1 minute
- Use a Webhook trigger for real-time response

## Data Not Syncing Correctly

### Missing or wrong data in workflow steps
1. Click a run in **Run History**
2. Expand each step to see the exact data passed between steps
3. Check your field mappings — use `{{step_name.field_name}}` syntax
4. Use a **Filter** step to inspect what data is flowing through

### Stale data (caching issue)
Some integrations (e.g., Google Sheets) may return cached data:
- Add a 5-second **Delay** step before the read action
- Use the integration's "refresh" option if available

## Google Sheets Sync Issues

Common causes of Google Sheets not syncing:
- **Spreadsheet not shared**: Share with the FlowSync service account email (shown in the integration settings)
- **Wrong sheet name**: Sheet names are case-sensitive
- **Quota exceeded**: Google limits Sheets API calls to 300/minute — add delays between bulk operations

## Salesforce Sync Issues

- **Object-level permissions**: Your Salesforce user needs read/write on the objects FlowSync accesses
- **API limit**: Salesforce Daily API calls — check your Salesforce API usage dashboard
- **Field-level security**: Some fields may be restricted; check with your Salesforce admin

## Related Articles
- [Common Errors](common-errors.md)
- [Webhook Setup](../integrations/webhook-setup.md)
- [Performance Tips](performance-tips.md)
