"""Low-level parsing helpers: text, amounts, and dates."""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation

from .labels import CURRENCY_ALIASES

DATE_FORMATS: list[str] = [
    "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y",
    "%m/%d/%Y", "%d %B %Y", "%d %b %Y", "%B %d, %Y",
]


def normalize(value: str) -> str:
    """Lowercase, strip accents, and collapse whitespace for label matching."""
    text = unicodedata.normalize("NFKD", value)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text.lower()).strip(" :-")


def clean(value: str) -> str:
    """Collapse whitespace and trim separators from an extracted value."""
    return re.sub(r"\s+", " ", value).strip(" :-")


def parse_amount(value: str) -> tuple[str, str]:
    """Parse a localized amount.

    Returns ``(amount, detected_currency)`` where amount is a plain decimal
    string (``"48500"``, ``"1487.5"``) or ``""`` when unparseable.
    Handles ``48 500,00 DA``, ``1,487.50 USD``, and ``€12.99``.
    """
    raw = clean(value)
    currency = ""
    lowered = raw.lower()
    for alias, code in CURRENCY_ALIASES.items():
        if alias in lowered:
            currency = code
            break

    numeric = re.sub(r"[^0-9,.\-]", "", raw)
    if not numeric or numeric in {"-", ".", ","}:
        return "", currency

    if "," in numeric and "." in numeric:
        if numeric.rfind(",") > numeric.rfind("."):
            numeric = numeric.replace(".", "").replace(",", ".")
        else:
            numeric = numeric.replace(",", "")
    elif "," in numeric:
        parts = numeric.split(",")
        if len(parts[-1]) == 3 and len(parts) > 1:
            numeric = numeric.replace(",", "")
        else:
            numeric = numeric.replace(",", ".")

    try:
        amount = Decimal(numeric)
    except InvalidOperation:
        return "", currency
    if amount < 0:
        return "", currency
    return format(amount.normalize(), "f"), currency


def parse_date(value: str) -> str:
    """Parse a date into ISO format (``YYYY-MM-DD``) or return ``""``."""
    raw = clean(value)
    match = re.search(r"\d{4}-\d{2}-\d{2}|\d{1,2}[/.\-]\d{1,2}[/.\-]\d{4}", raw)
    candidate = match.group() if match else raw
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(candidate, fmt).date().isoformat()
        except ValueError:
            continue
    return ""
