# Detailed Workflow Map

## Current-state audit findings

The documented process says: “an invoice arrives by email and AP enters it into NetSuite.”

The real process is more complex:

1. Invoices arrive from many supplier domains and aliases.
2. Attachments may be PDF, image, spreadsheet, or forwarded email.
3. Some suppliers use inconsistent invoice layouts.
4. The same invoice can be resent multiple times.
5. Vendor names may differ from the canonical NetSuite vendor record.
6. PO numbers may be missing, truncated, or embedded in free text.
7. AP analysts use tacit rules to decide whether an exception is routine or risky.
8. High-value or unmatched invoices require human escalation.

## Target-state operating map

| Step | Input | Action | Type | Output | Failure / fallback |
|---|---|---|---|---|---|
| 1 | Outlook email | Capture message + attachments | Deterministic | Intake envelope | Retry mailbox call; DLQ after max attempts |
| 2 | Sender + attachments | Validate sender, file type, size | Deterministic | Validated envelope | Reject/quarantine invalid input |
| 3 | Attachment | Extract text | Deterministic tool | Raw text | Retry parser; human review if unreadable |
| 4 | Raw text | Extract fields into schema | LLM judgment | Structured invoice | Schema validation; retry; human review |
| 5 | Structured invoice | Validate totals, tax, currency | Deterministic | Valid invoice | Stop on mismatch |
| 6 | Invoice ID + vendor | Duplicate check | Deterministic | Unique/not unique | Stop duplicate |
| 7 | Vendor + PO | Match NetSuite records | Deterministic | Record IDs | Escalate unresolved match |
| 8 | Notes + context | Classify exception | LLM judgment | Exception category + confidence | Low confidence → human |
| 9 | Policy + amount + confidence | Risk gate | Deterministic | Auto-route or review | Any policy violation → human |
| 10 | Review payload | Human approval | HITL | Approved/rejected | No post without approval |
| 11 | Approved payload | Create invoice in NetSuite | Deterministic | NetSuite invoice ID | Retry idempotently; alert if persistent |
| 12 | All events | Persist audit trail | Deterministic | Trace record | Fail closed if audit cannot be written |
| 13 | Final status | Notify AP / supplier | Deterministic | Notification | Retry asynchronously |

## Why AI is used only twice

### LLM Step A — field extraction
This is non-deterministic because invoice layouts differ widely and important values may be embedded in unstructured text.

### LLM Step B — exception classification
This is non-deterministic because exception explanations can include free-text notes such as:
- “same terms as last month”
- “PO pending approval”
- “shipping already approved by procurement”
- “vendor changed legal entity”

The model can interpret the language, but it **does not**:
- perform financial reconciliation,
- approve payment,
- update NetSuite directly,
- bypass policy,
- change permissions.

## Human-in-the-loop boundary

Human approval is required when:

- amount > configured threshold,
- vendor or PO match fails,
- confidence < 0.90,
- critical fields are missing,
- totals do not reconcile,
- invoice is flagged as duplicate,
- model output violates the schema,
- model suggests an unsupported action.

This creates a clear autonomy boundary and keeps financial accountability with the business.
