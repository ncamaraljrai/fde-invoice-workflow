import json
from typing import Dict, Any


class LLMError(Exception):
    pass


REQUIRED_FIELDS = {"invoice_id", "vendor_name", "amount", "currency", "po_number"}


def validate_schema(data: Dict[str, Any]) -> None:
    missing = REQUIRED_FIELDS - set(data.keys())
    if missing:
        raise LLMError(f"Missing required fields: {sorted(missing)}")

    if not isinstance(data["amount"], (int, float)) or data["amount"] <= 0:
        raise LLMError("amount must be a positive number")

    if not isinstance(data["currency"], str) or len(data["currency"]) != 3:
        raise LLMError("currency must be a 3-letter code")


class LLMService:
    """
    Mock LLM adapter.

    In production:
    - request strict structured JSON,
    - set timeout,
    - log prompt/model version,
    - never let the model call NetSuite directly.
    """

    def extract_invoice(self, raw_text: str) -> Dict[str, Any]:
        if not raw_text.strip():
            raise LLMError("Cannot extract from empty text")

        # Mock structured result.
        data = {
            "invoice_id": "INV-2026-001",
            "vendor_name": "Acme Components Ltd",
            "amount": 1250.50,
            "currency": "USD",
            "po_number": "PO-900",
            "confidence": 0.97,
        }
        validate_schema(data)
        return data

    def classify_exception(self, context: str) -> Dict[str, Any]:
        if not context.strip():
            return {"category": "none", "confidence": 1.0}

        return {
            "category": "po_mismatch",
            "confidence": 0.91,
        }
