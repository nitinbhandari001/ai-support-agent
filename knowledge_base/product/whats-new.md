# What's New in FlowSync

## February 2026 — v3.2

### AI-Assisted Workflow Building
Start typing a description of what you want to automate and FlowSync's AI will suggest a complete workflow structure. Available on Pro and Enterprise plans.

### Improved Error Handling
- New "Catch Error" step type — handle errors gracefully without stopping the workflow
- Error context (message, step, data) is now available as variables in error branches
- Configure per-step retry behaviour independently

### Bulk Workflow Operations
Select multiple workflows to: activate, deactivate, duplicate, or delete in one action.

---

## January 2026 — v3.1

### Custom Code Step (JavaScript)
Pro and Enterprise users can now run JavaScript directly in workflows:
```javascript
// Example: calculate total with tax
const total = input.amount * (1 + input.tax_rate);
return { total, formatted: `$${total.toFixed(2)}` };
```

### New Integrations
- **Linear**: Create issues, update status, query projects
- **Notion**: Create pages, append blocks, query databases
- **Snowflake**: Query and insert data

### Performance Improvements
- Workflow run start time reduced by 40%
- Run history loads 3x faster for accounts with large volumes

---

## December 2025 — v3.0

### Parallel Execution Branches
Run multiple workflow paths simultaneously. Dramatically reduces total run time for workflows that call multiple APIs independently.

### Data Store (Beta)
A built-in key-value store for workflows to read and write persistent data without an external database. Available on Starter and above.

### Redesigned Run History
Completely rebuilt run history with better filtering, search, and a new timeline view.

## Related Articles
- [Features Overview](features-overview.md)
- [Roadmap](roadmap.md)
- [Performance Tips](../troubleshooting/performance-tips.md)
