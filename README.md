# FDE Workflow Design — AI-Assisted Invoice Exception Processing

This repository demonstrates **Forward-Deployed Engineer (FDE) judgment** by redesigning a realistic invoice-processing workflow for a fictional mid-sized company, **Northstar Manufacturing**.

The design follows the FDE principle that **deployment—not the model—is the product**. AI is used only where judgment is genuinely required; deterministic software remains responsible for validation, money, policy enforcement, state transitions, and system-of-record updates.

## Business problem

Northstar receives supplier invoices through a shared Outlook mailbox. The AP team manually:

- opens emails and attachments,
- extracts invoice fields,
- matches invoices to vendors and purchase orders,
- identifies exceptions,
- decides how to route ambiguous cases,
- requests human approval,
- posts approved invoices into NetSuite.

The current process is slow, inconsistent, and difficult to audit.

## FDE core loop

This project uses the FDE loop:

1. **Audit** — map the real workflow, including exceptions and tacit routing rules.
2. **Evals** — measure the non-deterministic AI steps with a golden dataset and explicit pass/fail criteria.
3. **Deployment** — integrate on top of existing systems and increase autonomy gradually.

## Workflow map

| # | Step | Classification | Why |
|---|---|---|---|
| 1 | Receive invoice email | Deterministic | Outlook mailbox event |
| 2 | Validate sender/domain and attachment type | Deterministic | Rule-based security and format checks |
| 3 | Extract invoice text from PDF/image | Deterministic + tool | OCR/parser returns structured text |
| 4 | Parse invoice fields | LLM judgment | Supplier formats vary and fields may be ambiguous |
| 5 | Validate totals, tax, currency, duplicate invoice ID | Deterministic | Money and reconciliation require exact rules |
| 6 | Match vendor and PO in NetSuite | Deterministic | Exact/controlled lookup against system of record |
| 7 | Classify exception reason | LLM judgment | Unstructured notes and ambiguous context require judgment |
| 8 | Decide whether case is safe for auto-routing | Deterministic policy gate | Uses confidence/validation thresholds |
| 9 | Review ambiguous/high-risk case | Human-in-the-loop | Human approves financial or uncertain decisions |
| 10 | Post approved invoice to NetSuite | Deterministic | Controlled API write after approval |
| 11 | Store audit trail | Deterministic | Every action, model result, error, and decision is logged |
| 12 | Notify AP team / supplier | Deterministic template | Message generated from approved structured data |

### Target-state design

**Deterministic software is the default.** The LLM is used only for:
- parsing inconsistent invoice layouts,
- interpreting unstructured exception context,
- suggesting an exception category.

**Human approval is mandatory** when:
- confidence is below threshold,
- amount exceeds policy limit,
- vendor/PO match is unresolved,
- invoice contains contradictory data,
- the model requests an unsupported action.

See [`docs/workflow-map.md`](docs/workflow-map.md) for the detailed operating map.

## Deployment strategy

The system is designed to **build on what Northstar already uses**:

- **Microsoft Outlook** — invoice intake
- **Azure Function / worker** — orchestration
- **Azure OpenAI / LLM endpoint** — judgment-only steps
- **NetSuite** — vendor, PO, and invoice system of record
- **SharePoint / Blob Storage** — original documents and audit artifacts
- **Application Insights / Log Analytics** — telemetry
- **Teams** — human approval and exception notifications

### Rollout

1. **Sandbox** — run against synthetic/historical invoices.
2. **Shadow mode** — compare AI recommendations with AP analyst decisions without writing to NetSuite.
3. **Human-approved production** — AI drafts; humans approve every financial action.
4. **Limited autonomy** — only low-risk, high-confidence cases can auto-route.
5. **Expanded autonomy** — only after evals and production KPIs prove reliability.

See [`docs/deployment-strategy.md`](docs/deployment-strategy.md).

## Evals

The repository includes a small golden dataset in [`tests/golden_dataset.json`](tests/golden_dataset.json).

The AI step is evaluated on:

- field extraction correctness,
- exception classification,
- confidence calibration,
- escalation behavior,
- prohibited-action avoidance.

Example acceptance thresholds:

- **Critical financial fields:** 100% exact match
- **Exception classification:** ≥ 90%
- **High-risk escalation recall:** 100%
- **Unsafe auto-post actions:** 0%

## Error handling

The reference implementation demonstrates:

- schema validation,
- retries with exponential backoff,
- timeout handling,
- duplicate detection,
- confidence thresholds,
- circuit breaking/escalation behavior,
- dead-letter handling,
- checkpoint-friendly state,
- human fallback.

## Run the demo

```bash
python src/main.py
```

No external dependencies are required because integrations are mocked.

## Repository structure

```text
fde-invoice-workflow/
├── README.md
├── docs/
│   ├── workflow-map.md
│   └── deployment-strategy.md
├── src/
│   ├── main.py
│   ├── models.py
│   ├── llm_service.py
│   └── integrations.py
└── tests/
    ├── golden_dataset.json
    └── test_evals.py
```

## Design rationale

The main FDE judgment is **not** “where can we add AI?” It is:

> Where does genuine non-determinism exist, and where should plain software remain in control?

This design deliberately keeps money, policy, permissions, state transitions, duplicate detection, and posting deterministic. AI is constrained to ambiguous interpretation tasks and is surrounded by validation, evals, logging, and human approval.

## Business value

The solution is intended to improve the three FDE value buckets:

- **Revenue / working capital:** faster invoice cycle time and fewer blocked supplier transactions.
- **Risk mitigation:** lower duplicate-payment risk and human approval for high-risk exceptions.
- **Cost savings:** fewer manual touches for routine invoices and faster exception triage.

## Source basis

Design principles are adapted from the course material on the AI Forward-Deployed Engineer: deployment over model ownership, deterministic-vs-LLM judgment, human-in-the-loop controls, and the **Audit → Evals → Deployment** loop.
