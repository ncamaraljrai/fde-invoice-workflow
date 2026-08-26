from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Invoice:
    invoice_id: str
    vendor_name: str
    amount: float
    currency: str
    po_number: Optional[str]
    exception_reason: Optional[str] = None
    confidence: float = 0.0


@dataclass
class ProcessResult:
    status: str
    invoice: Optional[Invoice] = None
    errors: List[str] = field(default_factory=list)
    needs_human_review: bool = False
