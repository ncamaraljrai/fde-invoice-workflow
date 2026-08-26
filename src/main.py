from models import Invoice, ProcessResult
from llm_service import LLMService, LLMError
from integrations import NetSuiteClient, PermanentIntegrationError, retry_with_backoff


HUMAN_REVIEW_AMOUNT = 10_000
MIN_CONFIDENCE = 0.90


def financial_checks(invoice: Invoice) -> None:
    if invoice.amount <= 0:
        raise ValueError("Invoice amount must be greater than zero")
    if invoice.currency not in {"USD", "EUR", "BRL"}:
        raise ValueError(f"Unsupported currency: {invoice.currency}")


def process_invoice(raw_text: str) -> ProcessResult:
    llm = LLMService()
    netsuite = NetSuiteClient()

    try:
        # LLM judgment: unstructured invoice -> structured schema.
        extracted = llm.extract_invoice(raw_text)

        invoice = Invoice(
            invoice_id=extracted["invoice_id"],
            vendor_name=extracted["vendor_name"],
            amount=float(extracted["amount"]),
            currency=extracted["currency"],
            po_number=extracted.get("po_number"),
            confidence=float(extracted.get("confidence", 0.0)),
        )

        # Deterministic: financial validation.
        financial_checks(invoice)

        # Deterministic: controlled system-of-record lookup.
        match = retry_with_backoff(
            lambda: netsuite.find_vendor_and_po(invoice.vendor_name, invoice.po_number)
        )

        # LLM judgment: interpret ambiguous exception context.
        classification = llm.classify_exception(
            "PO on invoice differs from purchase order record"
        )
        invoice.exception_reason = classification["category"]

        # Deterministic risk gate.
        needs_human = (
            invoice.amount > HUMAN_REVIEW_AMOUNT
            or invoice.confidence < MIN_CONFIDENCE
            or classification["confidence"] < MIN_CONFIDENCE
            or not match["exact_match"]
        )

        if needs_human:
            return ProcessResult(
                status="REVIEW_REQUIRED",
                invoice=invoice,
                needs_human_review=True,
            )

        # Deterministic write. In a real deployment this should occur only
        # after required approval and should be idempotent.
        netsuite_id = retry_with_backoff(
            lambda: netsuite.create_invoice(
                payload={
                    "invoice_id": invoice.invoice_id,
                    "vendor_name": invoice.vendor_name,
                    "amount": invoice.amount,
                    "currency": invoice.currency,
                    "po_number": invoice.po_number,
                },
                idempotency_key=invoice.invoice_id,
            )
        )

        return ProcessResult(
            status=f"POSTED:{netsuite_id}",
            invoice=invoice,
        )

    except (LLMError, ValueError, PermanentIntegrationError) as exc:
        # Fail closed for invalid, unsafe, or permanent errors.
        return ProcessResult(
            status="FAILED",
            errors=[str(exc)],
            needs_human_review=True,
        )
    except Exception as exc:
        # Unknown errors are never silently ignored.
        return ProcessResult(
            status="FAILED_UNEXPECTED",
            errors=[repr(exc)],
            needs_human_review=True,
        )


if __name__ == "__main__":
    result = process_invoice("Mock supplier invoice text")
    print(result)
