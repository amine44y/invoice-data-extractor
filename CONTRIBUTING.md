# Contributing

Thanks for your interest in improving Invoice Data Extractor.

## Setup

```bash
git clone <repository-url>
cd invoice-data-extractor
python3 -m unittest discover -s tests -v
```

No dependencies are needed for TXT invoices and tests. For PDF support:

```bash
pip install -r requirements.txt
```

## Guidelines

- Keep the core dependency-free; new runtime dependencies need a clear reason.
- Add a test for every behavior change, especially new labels, amount
  formats, and date formats.
- Use only fictional data in samples and tests — never real invoices,
  names, tax IDs, or bank details.
- Keep modules focused: labels in `labels.py`, low-level parsing in
  `parsing.py`, extraction/validation in `extractor.py`, file I/O in
  `files.py`, and argument handling in `cli.py`.
- Run the full test suite and the demo before opening a pull request:

```bash
python3 -m unittest discover -s tests -v
python3 invoice_extractor.py examples/invoice_en.txt examples/invoice_fr.txt examples/invoice_ar.txt --output-dir examples/output
```

## Adding a language or label

1. Add the label variants to `invoice_data_extractor/labels.py`.
2. Add a fictional sample or a unit test covering the new label.
3. Mention the change in `CHANGELOG.md` under "Unreleased".
