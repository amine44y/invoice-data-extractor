#!/usr/bin/env python3
"""Convenience entry point: ``python3 invoice_extractor.py INVOICE...``.

The implementation lives in the ``invoice_data_extractor`` package; this
module re-exports its public API for simple scripts and tests.
"""

from invoice_data_extractor import (  # noqa: F401
    Invoice,
    InvoiceFileError,
    Issue,
    extract_files,
    extract_invoice,
    extract_labeled_values,
    parse_amount,
    parse_date,
    read_text,
)
from invoice_data_extractor.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
