# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-12

### Added

- CLI to extract invoice number, dates, supplier, customer, currency,
  subtotal, tax, and total from `.txt` invoices (standard library only)
  and `.pdf` invoices (optional `pypdf`).
- English, French, and Arabic field-label dictionaries.
- Localized amount parsing (`48 500,00 DA`, `1,487.50 USD`, `€12.99`)
  and ISO date normalization.
- Validation: missing/unparseable fields and subtotal + tax vs. total
  cross-check, with a confidence score and `needs_review` flag.
- Outputs: `invoices.csv`, `invoices.json`, `issues.csv`, `report.md`.
- Fictional EN/FR/AR sample invoices, unit tests, and CI workflow.
