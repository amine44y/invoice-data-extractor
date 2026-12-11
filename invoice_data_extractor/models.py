"""Data models for extracted invoices and validation issues."""

from __future__ import annotations

from dataclasses import dataclass, field

FIELDS: list[str] = [
    "source_file",
    "invoice_number",
    "invoice_date",
    "supplier",
    "customer",
    "currency",
    "subtotal",
    "tax",
    "total",
    "due_date",
    "confidence",
    "needs_review",
]

REQUIRED_FIELDS: list[str] = [
    "invoice_number",
    "invoice_date",
    "supplier",
    "customer",
    "currency",
    "total",
]


@dataclass
class Issue:
    """One validation problem found in an invoice."""

    source_file: str
    field: str
    issue: str
    value: str = ""


@dataclass
class Invoice:
    """Structured invoice data plus quality signals."""

    source_file: str
    invoice_number: str = ""
    invoice_date: str = ""
    supplier: str = ""
    customer: str = ""
    currency: str = ""
    subtotal: str = ""
    tax: str = ""
    total: str = ""
    due_date: str = ""
    confidence: int = 100
    needs_review: str = "no"
    issues: list[Issue] = field(default_factory=list)
