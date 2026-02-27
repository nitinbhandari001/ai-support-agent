# Data Export

Export your FlowSync data for backup, migration, or compliance purposes.

## Exporting Your Account Data

### Full Account Export
1. Go to **Settings → Data → Export**
2. Click **Request Export**
3. Choose what to include:
   - Workflows (definitions)
   - Run history and logs
   - Integration configurations (credentials excluded)
   - Team members and roles
4. Click **Generate Export**
5. You'll receive an email with a download link within 30 minutes

The export is a ZIP file containing JSON files for each data type.

## Exporting Run History

To export run logs for a specific time range:
1. Go to **Run History**
2. Use the date filter to set your range
3. Click **Export CSV**

CSV columns: `run_id, workflow_name, status, started_at, duration_ms, error_message`

## Exporting Individual Workflow Definitions

1. Open a workflow
2. Click the three-dot menu → **Export**
3. Download as JSON

You can re-import this JSON into any FlowSync account (same or different workspace).

## Importing Workflows

1. Go to **Workflows → + New Workflow → Import**
2. Upload a workflow JSON file
3. Review and update any integration credentials
4. Activate the workflow

## Compliance Exports (Enterprise)

Enterprise customers can request:
- **GDPR data subject access requests**: Email privacy@flowsync.io
- **Audit log exports**: Available via API at `GET /v1/audit-logs`
- **Custom data retention**: Configurable in Enterprise settings

## Data Retention Policy

| Data Type | Retention Period |
|-----------|-----------------|
| Run logs (Free) | 7 days |
| Run logs (Starter) | 30 days |
| Run logs (Pro) | 90 days |
| Run logs (Enterprise) | Custom |
| Workflow definitions | Until deleted |
| Billing records | 7 years (legal requirement) |

## Related Articles
- [Account Deletion](../account/account-deletion.md)
- [Account Settings](../account/account-settings.md)
- [API Overview](../integrations/api-overview.md)
