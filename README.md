<div align="center">

# Invoice Data Extractor

### Turn invoice text and PDFs into clean CSV and JSON your accounting tools can import.

Built with Python for small businesses, bookkeepers, and freelancers who retype invoice data by hand.

</div>

---

## The Problem

Invoices arrive as PDFs and text files in different languages and layouts. Copying the invoice number, dates, supplier, tax, and total into a spreadsheet by hand is slow, and a single typing error can break a payment or a tax report.

## What This Tool Does

- Reads **TXT** invoices with the Python standard library only
- Reads **PDF** invoices when the optional `pypdf` package is installed
- Understands field labels in **English, French, and Arabic**
  (`Invoice Number`, `Numéro de facture`, `رقم الفاتورة`, ...)
- Extracts invoice number, invoice date, due date, supplier, customer,
  currency, subtotal, tax, and total
- Parses localized amounts such as `48 500,00 DA`, `1,487.50 USD`, `€12.99`
- Normalizes dates to ISO format (`2026-12-05`)
- Cross-checks that **subtotal + tax = total** and flags mismatches
- Gives every invoice a **confidence score** and a `needs_review` flag
- Writes `invoices.csv`, `invoices.json`, `issues.csv`, and `report.md`

## Before and After

| Before (raw invoice text) | After (structured row) |
|---|---|
| `Numéro de facture : F-2026-0891` | `invoice_number = F-2026-0891` |
| `Date de facture : 05/12/2026` | `invoice_date = 2026-12-05` |
| `Total TTC : 57 715,00 DA` | `total = 57715`, `currency = DZD` |
| Subtotal + tax ≠ total | Flagged in `issues.csv`, `needs_review = yes` |
| Missing supplier or date | Flagged as `missing`, confidence lowered |

## Usage

```bash
python3 invoice_extractor.py \
  examples/invoice_en.txt \
  examples/invoice_fr.txt \
  examples/invoice_ar.txt \
  --output-dir examples/output
```

Outputs:

```text
examples/output/invoices.csv
examples/output/invoices.json
examples/output/issues.csv
examples/output/report.md
```

All sample invoices are fictional. One sample intentionally has a wrong
total so you can see how the review flags work.

## PDF Support

```bash
pip install -r requirements.txt
python3 invoice_extractor.py invoice.pdf --output-dir output
```

Scanned image-only PDFs need OCR first; this tool extracts embedded text.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Architecture

```text
invoice_data_extractor/
├── models.py      # Invoice / Issue dataclasses and output fields
├── labels.py      # EN/FR/AR field labels and currency aliases
├── parsing.py     # text normalization, amount and date parsing
├── extractor.py   # labeled-value extraction, validation, confidence
├── files.py       # TXT/PDF reading, CSV/JSON/report writing
└── cli.py         # argument parsing and error handling
invoice_extractor.py   # convenience entry point
tests/                 # unittest suite
examples/              # fictional EN/FR/AR invoices + generated outputs
```

The core has no third-party dependencies. `pypdf` is only used to read
embedded text from PDF files.

## Limitations

- Extraction is label-based (`Label: value`). Invoices whose fields are
  laid out in tables without labels, or with labels in other languages,
  may extract partially — missing fields are flagged, never guessed.
- Scanned image-only PDFs need OCR before this tool can read them.
- Line items are not extracted yet; only header and totals fields.
- Amounts assume the last separator rules documented in `parsing.py`;
  unusual formats are flagged as unparseable instead of silently wrong.
- Always review `needs_review = yes` rows before accounting use. This
  tool assists data entry; it is not accounting or tax advice.

## Security & Privacy

- Runs fully offline; invoice data never leaves your machine.
- No credentials, API keys, or network calls are involved.
- Treat input invoices as sensitive financial documents: keep them out
  of version control (see `.gitignore`) and share outputs carefully.
- Sample data in this repository is fictional.

## Roadmap

- OCR for scanned invoices
- Line-item extraction (description, quantity, unit price)
- Supplier-specific templates
- Excel workbook output with formatting
- Web upload interface and API

## Use Case

A practical portfolio and service prototype: start by extracting a client's
invoice backlog into a spreadsheet, flag what needs human review, then turn
repeated layouts into reusable templates.

## License

MIT
