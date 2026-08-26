import time
from typing import Dict, Any


class TransientIntegrationError(Exception):
    pass


class PermanentIntegrationError(Exception):
    pass


class NetSuiteClient:
    """Mock client. Real implementation should use idempotency keys."""

    def find_vendor_and_po(self, vendor_name: str, po_number: str | None) -> Dict[str, Any]:
        if not vendor_name:
            raise PermanentIntegrationError("Vendor name is required")
        return {
            "vendor_id": "V-100",
            "po_id": "PO-900" if po_number else None,
            "exact_match": bool(po_number),
        }

    def create_invoice(self, payload: Dict[str, Any], idempotency_key: str) -> str:
        if not idempotency_key:
            raise PermanentIntegrationError("Idempotency key is required")
        return "NS-INV-12345"


def retry_with_backoff(fn, attempts: int = 4):
    """Retry transient failures using exponential backoff."""
    delay = 1
    last_error = None

    for attempt in range(attempts):
        try:
            return fn()
        except TransientIntegrationError as exc:
            last_error = exc
            if attempt == attempts - 1:
                break
            time.sleep(delay)
            delay = min(delay * 2, 16)

    raise last_error or RuntimeError("Retry failed without captured error")
