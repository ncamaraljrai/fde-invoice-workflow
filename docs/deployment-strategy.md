# Deployment Strategy

## Principle

The deployment should fit the client's operating environment instead of forcing a migration.

## Existing systems

| Existing system | Role in target architecture | Integration |
|---|---|---|
| Outlook shared mailbox | Intake channel | Microsoft Graph / mailbox event |
| Azure Function / worker | Orchestration | Event-driven processing |
| Azure OpenAI | LLM judgment only | Structured JSON response |
| NetSuite | System of record | REST/SuiteTalk APIs |
| SharePoint / Blob Storage | Document retention | Store source invoice + trace |
| Application Insights | Observability | Metrics, traces, failures |
| Microsoft Teams | HITL approval | Adaptive card / approval action |

## Logical architecture

```text
Outlook
   |
   v
Intake Function
   |
   v
Validation + OCR/Parsing
   |
   +------ invalid --------> Quarantine / Human Review
   |
   v
LLM Structured Extraction
   |
   v
Schema Validation
   |
   +------ invalid --------> Retry -> Human Review
   |
   v
Deterministic Financial Checks
   |
   v
NetSuite Vendor / PO Match
   |
   +------ unresolved -----> Human Review
   |
   v
LLM Exception Classification
   |
   v
Deterministic Risk Gate
   |
   +------ high risk ------> Teams Approval
   |
   v
NetSuite Post (idempotent)
   |
   v
Audit + Monitoring + Notification
```

## Rollout phases

### Phase 1 — Sandbox
- Historical/synthetic invoices only.
- No writes to NetSuite.
- Measure extraction and classification quality.

### Phase 2 — Shadow mode
- Run in parallel with AP analysts.
- Compare model output against analyst decisions.
- Build failure taxonomy and improve the golden dataset.

### Phase 3 — Human-approved production
- AI can prepare and route.
- Every financial post requires human approval.
- Full audit trail required.

### Phase 4 — Limited autonomy
Only allow auto-routing when:
- confidence >= 0.95,
- amount is below policy threshold,
- vendor + PO match is exact,
- all critical fields validate,
- eval performance remains above threshold.

## Evals before deployment

Critical gates:
- 100% high-risk escalation recall.
- 0 unsafe auto-post actions.
- 100% exact match for totals/currency on approved runs.
- >= 90% exception classification accuracy.

## Production metrics

### Reliability
- success rate,
- retry rate,
- DLQ count,
- average processing latency,
- NetSuite API error rate.

### AI quality
- extraction pass rate,
- exception classification accuracy,
- low-confidence rate,
- human override rate.

### Business
- manual touches per invoice,
- average invoice cycle time,
- duplicate-payment prevention,
- cost per processed invoice.

## Security and governance

- Managed identity / workload identity where available.
- Secrets stored in a vault, never in source.
- Least-privilege NetSuite integration user.
- PII minimization in prompts.
- Full traceability from email to final NetSuite record.
- Prompt/model version captured in every audit record.
