# Common Error Codes

This article explains the most common errors you'll encounter in FlowSync and how to fix them.

## Workflow Execution Errors

### ERR-1001: Connection Timeout
**Cause**: The external service did not respond within 30 seconds.
**Fix**:
- Check the external service's status page
- Add a retry step in your workflow (Workflow settings → Error Handling → Retry on timeout)
- Increase timeout in the action's advanced settings

### ERR-1002: Authentication Failed
**Cause**: The integration's credentials have expired or been revoked.
**Fix**:
1. Go to **Integrations**
2. Find the affected integration
3. Click **Reconnect** and re-authorise
4. Re-run the workflow

### ERR-1003: Data Validation Error
**Cause**: The data passed to an action doesn't match the expected format.
**Fix**:
- Check the step's input mapping
- Use the **Test** button to inspect the data at each step
- Add a Transform step to reformat data if needed

### ERR-1004: Rate Limit Hit
**Cause**: The external service's rate limit was reached.
**Fix**:
- Add a **Delay** step between bulk operations
- Contact the external service to raise your rate limit
- See [API Rate Limits](../integrations/api-rate-limits.md)

## HTTP Status Codes

| Code | Meaning | Common Cause |
|------|---------|-------------|
| 400 | Bad Request | Invalid input data |
| 401 | Unauthorised | Missing or expired API key |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource doesn't exist |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Server Error | External service issue |
| 503 | Service Unavailable | External service is down |

## Webhook Errors

### Webhook not receiving data
1. Verify the URL is correct and the workflow is **Active**
2. Check the external system's webhook delivery logs
3. Test with a manual cURL request
4. Check your firewall isn't blocking `hooks.flowsync.io`

### Signature verification failing
- Ensure you're signing the raw request body, not parsed JSON
- Check that the secret matches exactly (no trailing spaces)

## Related Articles
- [Sync Issues](sync-issues.md)
- [Login Problems](login-problems.md)
- [Webhook Setup](../integrations/webhook-setup.md)
