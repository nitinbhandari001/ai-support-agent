# API Overview

The FlowSync REST API lets you manage workflows, trigger runs, and access data programmatically.

## Base URL

```
https://api.flowsync.io/v1
```

## Authentication

All API requests require an API key in the `Authorization` header:

```bash
curl https://api.flowsync.io/v1/workflows \
  -H "Authorization: Bearer YOUR_API_KEY"
```

Generate API keys from **Settings → API Keys**. Keys are scoped to your account and have the same permissions as your user role.

## Key Endpoints

### Workflows

```
GET    /v1/workflows              # List all workflows
POST   /v1/workflows              # Create workflow
GET    /v1/workflows/{id}         # Get workflow
PUT    /v1/workflows/{id}         # Update workflow
DELETE /v1/workflows/{id}         # Delete workflow
POST   /v1/workflows/{id}/run     # Trigger a manual run
```

### Run History

```
GET /v1/runs                      # List runs (filter: workflow_id, status, from, to)
GET /v1/runs/{id}                 # Get run details with step logs
```

### Integrations

```
GET  /v1/integrations             # List connected integrations
POST /v1/integrations/{name}/test # Test integration connection
```

## Request Format

All POST/PUT requests use JSON:

```bash
curl -X POST https://api.flowsync.io/v1/workflows/{id}/run \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input": {"key": "value"}}'
```

## Response Format

All responses are JSON. Successful responses return a `data` key:

```json
{
  "data": { ... },
  "meta": { "request_id": "req_abc123" }
}
```

Errors return an `error` key:

```json
{
  "error": {
    "code": "workflow_not_found",
    "message": "Workflow with id 'wf_xyz' does not exist"
  }
}
```

## Related Articles
- [API Rate Limits](api-rate-limits.md)
- [Webhook Setup](webhook-setup.md)
- [Account Settings](../account/account-settings.md)
