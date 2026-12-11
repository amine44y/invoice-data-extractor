"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .files import InvoiceFileError, extract_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="invoice-extractor",
        description=(
            "Extract structured data (number, dates, supplier, customer, "
            "currency, subtotal, tax, total) from invoice .txt/.pdf files "
            "with English, French, or Arabic labels."
        ),
        epilog=(
            "Example:\n"
            "  python3 invoice_extractor.py examples/invoice_en.txt "
            "examples/invoice_fr.txt --output-dir output\n\n"
            "Outputs: invoices.csv, invoices.json, issues.csv, report.md"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "inputs", nargs="+", type=Path, metavar="INVOICE",
        help="one or more invoice files (.txt, or .pdf with pypdf installed)",
    )
    parser.add_argument(
        "-o", "--output-dir", type=Path, default=Path("output"),
        help="directory for output files (default: %(default)s)",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns 0 on success, 1 on a handled error."""
    args = build_parser().parse_args(argv)
    try:
        summary = extract_files(args.inputs, args.output_dir)
    except InvoiceFileError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: could not write outputs: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
