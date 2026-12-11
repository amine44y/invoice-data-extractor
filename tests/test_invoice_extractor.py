import tempfile
import unittest
from pathlib import Path

from invoice_data_extractor import (
    extract_files,
    extract_invoice,
    parse_amount,
    parse_date,
)
from invoice_data_extractor.cli import main as cli_main


class InvoiceExtractorTests(unittest.TestCase):
    def test_parse_amounts_and_dates(self):
        self.assertEqual(parse_amount("48 500,00 DA"), ("48500", "DZD"))
        self.assertEqual(parse_amount("1,487.50 USD"), ("1487.5", "USD"))
        self.assertEqual(parse_amount("€12.99"), ("12.99", "EUR"))
        self.assertEqual(parse_date("05/12/2026"), "2026-12-05")
        self.assertEqual(parse_date("2026-12-01"), "2026-12-01")

    def test_extracts_french_invoice(self):
        text = (
            "Numéro de facture : F-1\n"
            "Date de facture : 05/12/2026\n"
            "Fournisseur : Sahara Distribution\n"
            "Client : Café El Baraka\n"
            "Total HT : 100,00 DA\n"
            "TVA : 19,00 DA\n"
            "Total TTC : 119,00 DA\n"
        )
        invoice = extract_invoice(text, "fr.txt")
        self.assertEqual(invoice.invoice_number, "F-1")
        self.assertEqual(invoice.invoice_date, "2026-12-05")
        self.assertEqual(invoice.supplier, "Sahara Distribution")
        self.assertEqual(invoice.total, "119")
        self.assertEqual(invoice.currency, "DZD")
        self.assertEqual(invoice.needs_review, "no")

    def test_flags_total_mismatch_and_missing_fields(self):
        text = (
            "رقم الفاتورة: DZ-9\n"
            "المبلغ قبل الضريبة: 100.00 دج\n"
            "الضريبة: 19.00 دج\n"
            "المبلغ الإجمالي: 150.00 دج\n"
        )
        invoice = extract_invoice(text, "ar.txt")
        kinds = {issue.issue for issue in invoice.issues}
        self.assertIn("total_mismatch", kinds)
        self.assertIn("missing", kinds)
        self.assertEqual(invoice.needs_review, "yes")
        self.assertLess(invoice.confidence, 100)

    def test_extract_files_writes_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "inv.txt"
            sample.write_text(
                "Invoice Number: INV-1\n"
                "Invoice Date: 2026-12-01\n"
                "Supplier: Acme\n"
                "Customer: Beta\n"
                "Total: 119.00 USD\n",
                encoding="utf-8",
            )
            summary = extract_files([sample], root / "output")
            self.assertEqual(summary["invoices"], 1)
            for name in ("invoices.csv", "invoices.json", "issues.csv", "report.md"):
                self.assertTrue((root / "output" / name).exists(), name)

    def test_cli_reports_missing_file_without_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            exit_code = cli_main([str(Path(tmp) / "nope.txt")])
            self.assertEqual(exit_code, 1)

    def test_cli_rejects_unsupported_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "invoice.docx"
            bad.write_text("Invoice Number: X", encoding="utf-8")
            self.assertEqual(cli_main([str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()
