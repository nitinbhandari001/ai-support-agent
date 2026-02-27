# API Rate Limits

To ensure fair usage and platform stability, FlowSync enforces rate limits on all API requests.

## Rate Limit Tiers

| Plan | Requests/minute | Requests/hour | Burst |
|------|-----------------|---------------|-------|
| Free | 20 | 500 | 30 |
| Starter | 60 | 2,000 | 100 |
| Pro | 200 | 10,000 | 300 |
| Enterprise | Custom | Custom | Custom |

## Rate Limit Headers

Every API response includes rate limit information:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 42
X-RateLimit-Reset: 1735689600
```

- `X-RateLimit-Limit`: Your limit for the current window
- `X-RateLimit-Remaining`: Requests left in the current window
- `X-RateLimit-Reset`: Unix timestamp when the window resets

## Handling 429 Too Many Requests

When you exceed the limit, the API returns HTTP 429:

```json
{
  "error": {
    "code": "rate_limit_exceeded",
    "message": "Too many requests. Retry after 42 seconds.",
    "retry_after": 42
  }
}
```

Best practices for handling 429:
1. Check `X-RateLimit-Remaining` before each request
2. Use the `retry_after` value (or `X-RateLimit-Reset`) for exponential backoff
3. Cache API responses where possible

```python
import time

def api_request_with_retry(url, headers, max_retries=3):
    for attempt in range(max_retries):
        resp = requests.get(url, headers=headers)
        if resp.status_code == 429:
            retry_after = int(resp.json()["error"]["retry_after"])
            time.sleep(retry_after)
            continue
        return resp
    raise Exception("Rate limit exceeded after retries")
```

## Webhook Rate Limits

Incoming webhooks (from external systems to FlowSync) are limited separately:
- Free: 10 webhooks/minute per endpoint
- Starter: 60/minute
- Pro: 300/minute

## Related Articles
- [API Overview](api-overview.md)
- [Webhook Setup](webhook-setup.md)
