# Webhook Setup

Webhooks allow external systems to trigger FlowSync workflows when events happen.

## Creating a Webhook Trigger

1. Create a new workflow or open an existing one
2. Select **Webhook** as the trigger
3. FlowSync generates a unique webhook URL, e.g.:
   ```
   https://hooks.flowsync.io/trigger/wh_abc123xyz
   ```
4. Copy this URL and paste it into your external system (GitHub, Stripe, etc.)
5. Activate your workflow

## Sending Data to a Webhook

POST JSON data to your webhook URL:

```bash
curl -X POST https://hooks.flowsync.io/trigger/wh_abc123xyz \
  -H "Content-Type: application/json" \
  -d '{"event": "payment.completed", "amount": 99.00, "customer_id": "cus_123"}'
```

The data is available in your workflow as `trigger.body`.

## Webhook Security

### Secret Verification
Add a webhook secret to verify requests are genuine:
1. In your workflow trigger settings, click **Generate Secret**
2. Add the secret to your external system's webhook config
3. FlowSync will verify the `X-FlowSync-Signature` header on each request

The signature is a HMAC-SHA256 of the raw request body:
```python
import hmac, hashlib
sig = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
# Compare to X-FlowSync-Signature header
```

### IP Allowlisting
Enterprise plans can restrict webhooks to specific IP ranges. Contact support to configure.

## Debugging Webhooks

1. Go to your workflow → **Run History**
2. Each webhook trigger shows the full request payload
3. Use **Re-run** to replay a failed webhook with the same payload

## Webhook Retries

If your webhook handler returns a non-2xx status, FlowSync retries:
- 1st retry: 5 minutes
- 2nd retry: 30 minutes
- 3rd retry: 2 hours
- Final failure: marked as error in run history

## Related Articles
- [API Overview](api-overview.md)
- [API Rate Limits](api-rate-limits.md)
- [Common Errors](../troubleshooting/common-errors.md)
