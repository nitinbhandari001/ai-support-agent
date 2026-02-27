# Performance Tips

Optimise your FlowSync workflows to run faster and more reliably.

## Reduce Unnecessary Steps

- **Remove debug steps** in production (e.g., Slack notifications you added while testing)
- **Combine actions** where possible — some integrations support bulk operations
- **Use filters early** — place Filter steps near the start to avoid processing records that don't need it

## Use Webhooks Instead of Polling

Polling checks for new data every N minutes; webhooks fire instantly:
- Replace "New row in Google Sheets" (polling) with a webhook triggered by a Google Apps Script
- Replace "New email" triggers with Gmail's Push Notifications

See [Webhook Setup](../integrations/webhook-setup.md).

## Parallel Branches

FlowSync supports parallel execution branches in Pro and Enterprise plans:
1. Add a **Branch** step
2. Configure multiple paths that run simultaneously
3. Use a **Merge** step to wait for all branches before continuing

Example: Send Slack message AND create HubSpot contact AND update spreadsheet — all at the same time.

## Optimise External API Calls

- **Cache lookups**: If you call an API to look up the same data repeatedly, use FlowSync's Data Store to cache results with a TTL
- **Batch requests**: Many APIs support bulk endpoints — use them when processing lists
- **Avoid N+1 patterns**: Don't loop over a list and make one API call per item if a bulk endpoint exists

## Workflow Run Limits

If you're hitting monthly run limits:
- **Deactivate unused workflows** — they may be triggering more than expected
- **Add filter conditions** to the trigger to ignore irrelevant events
- **Upgrade your plan** or purchase add-on run packs (Pro plan)

## Monitoring Workflow Performance

1. Go to **Run History**
2. Click a run and expand steps to see duration per step
3. Steps with duration > 10s are candidates for optimisation
4. Set up error alerts in **Settings → Notifications**

## Related Articles
- [Sync Issues](sync-issues.md)
- [Common Errors](common-errors.md)
- [API Rate Limits](../integrations/api-rate-limits.md)
