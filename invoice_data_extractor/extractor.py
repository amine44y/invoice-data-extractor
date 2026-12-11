"""Core extraction and validation logic."""

from __future__ import annotations

from decimal import Decimal

from .labels import CURRENCY_ALIASES, LABELS
from .models import REQUIRED_FIELDS, Invoice, Issue
from .parsing import clean, normalize, parse_amount, parse_date

# Tolerance for the subtotal + tax = total cross-check (rounding).
TOTAL_TOLERANCE = Decimal("0.02")


def extract_labeled_values(text: str) -> dict[str, str]:
    """Find ``Label: value`` pairs using EN/FR/AR label dictionaries.

    The first occurrence of each field wins, so header fields take
    precedence over repeated mentions later in the document.
    """
    label_to_field: dict[str, str] = {}
    for field_name, labels in LABELS.items():
        for label in labels:
            label_to_field[normalize(label)] = field_name

    values: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line and "：" not in line:
            continue
        label_part, _, value_part = line.replace("：", ":").partition(":")
        field_name = label_to_field.get(normalize(label_part))
        value = clean(value_part)
        if field_name and value and field_name not in values:
            values[field_name] = value
    return values


def extract_invoice(text: str, source_file: str) -> Invoice:
    """Extract and validate one invoice from plain text.

    Never raises on malformed content: problems are reported as
    :class:`~invoice_data_extractor.models.Issue` entries, reflected in the
    confidence score, and flagged with ``needs_review = "yes"``.
    """
    values = extract_labeled_values(text)
    invoice = Invoice(source_file=source_file)
    issues: list[Issue] = []

    invoice.invoice_number = clean(values.get("invoice_number", ""))
    invoice.supplier = clean(values.get("supplier", ""))
    invoice.customer = clean(values.get("customer", ""))

    for date_field in ("invoice_date", "due_date"):
        raw = values.get(date_field, "")
        parsed = parse_date(raw) if raw else ""
        setattr(invoice, date_field, parsed)
        if raw and not parsed:
            issues.append(Issue(source_file, date_field, "unparseable_date", raw))

    detected_currency = ""
    for money_field in ("subtotal", "tax", "total"):
        raw = values.get(money_field, "")
        amount, currency = parse_amount(raw) if raw else ("", "")
        setattr(invoice, money_field, amount)
        detected_currency = detected_currency or currency
        if raw and not amount:
            issues.append(Issue(source_file, money_field, "unparseable_amount", raw))

    currency_raw = clean(values.get("currency", ""))
    invoice.currency = (
        CURRENCY_ALIASES.get(normalize(currency_raw), currency_raw.upper())
        or detected_currency
    )

    for field_name in REQUIRED_FIELDS:
        if not getattr(invoice, field_name):
            issues.append(Issue(source_file, field_name, "missing"))

    if invoice.subtotal and invoice.tax and invoice.total:
        expected = Decimal(invoice.subtotal) + Decimal(invoice.tax)
        if abs(expected - Decimal(invoice.total)) > TOTAL_TOLERANCE:
            issues.append(Issue(
                source_file, "total", "total_mismatch",
                f"{invoice.subtotal} + {invoice.tax} != {invoice.total}",
            ))

    missing = sum(1 for f in REQUIRED_FIELDS if not getattr(invoice, f))
    invoice.confidence = max(0, 100 - missing * 12 - len(issues) * 4)
    invoice.needs_review = "yes" if issues or invoice.confidence < 85 else "no"
    invoice.issues = issues
    return invoice
