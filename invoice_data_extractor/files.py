"""File input/output: reading invoices and writing result files."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

from .extractor import extract_invoice
from .models import FIELDS, Invoice, Issue


class InvoiceFileError(Exception):
    """Raised when an input file cannot be read or is unsupported."""


def read_text(path: Path) -> str:
    """Read invoice text from a .txt file, or a .pdf via optional pypdf."""
    if not path.is_file():
        raise InvoiceFileError(f"Input file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return path.read_text(encoding="utf-8-sig", errors="replace")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise InvoiceFileError(
                "PDF support requires pypdf: pip install -r requirements.txt"
            ) from exc
        try:
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:  # pypdf raises several error types
            raise InvoiceFileError(f"Could not read PDF {path.name}: {exc}") from exc
    raise InvoiceFileError(
        f"Unsupported file type: {path.name}. Use .txt or .pdf."
    )


def invoice_row(invoice: Invoice) -> dict[str, object]:
    """Flatten an invoice into an output row (without its issue list)."""
    data = asdict(invoice)
    data.pop("issues", None)
    return {field_name: data[field_name] for field_name in FIELDS}


def _write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def build_report(invoices: list[Invoice], issues: list[Issue]) -> str:
    """Build the Markdown summary report."""
    review = sum(1 for inv in invoices if inv.needs_review == "yes")
    lines = [
        "# Invoice Extraction Report",
        "",
        f"- Invoices processed: **{len(invoices)}**",
        f"- Issues found: **{len(issues)}**",
        f"- Invoices needing review: **{review}**",
        "",
        "| Invoice | Supplier | Total | Currency | Confidence | Review |",
        "|---|---|---:|---|---:|---|",
    ]
    for inv in invoices:
        lines.append(
            f"| {inv.invoice_number or '-'} | {inv.supplier or '-'} | "
            f"{inv.total or '-'} | {inv.currency or '-'} | "
            f"{inv.confidence} | {inv.needs_review} |"
        )
    lines.extend([
        "",
        "Review rows marked `needs_review = yes` in `issues.csv` before "
        "importing the data into accounting software.",
        "",
    ])
    return "\n".join(lines)


def extract_files(input_paths: list[Path], output_dir: Path) -> dict[str, int]:
    """Extract every input invoice and write CSV/JSON/issues/report outputs.

    Raises :class:`InvoiceFileError` on the first unreadable input, before
    writing any output, so partial results are never produced silently.
    """
    invoices: list[Invoice] = []
    issues: list[Issue] = []
    for path in input_paths:
        invoice = extract_invoice(read_text(path), path.name)
        invoices.append(invoice)
        issues.extend(invoice.issues)

    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [invoice_row(inv) for inv in invoices]
    _write_csv(output_dir / "invoices.csv", rows, FIELDS)
    (output_dir / "invoices.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    _write_csv(
        output_dir / "issues.csv",
        [asdict(issue) for issue in issues],
        ["source_file", "field", "issue", "value"],
    )
    (output_dir / "report.md").write_text(
        build_report(invoices, issues), encoding="utf-8"
    )
    return {
        "invoices": len(invoices),
        "issues": len(issues),
        "needs_review": sum(1 for inv in invoices if inv.needs_review == "yes"),
    }
