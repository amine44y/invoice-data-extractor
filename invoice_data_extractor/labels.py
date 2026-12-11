"""Field labels in English, French, and Arabic."""

from __future__ import annotations

LABELS: dict[str, list[str]] = {
    "invoice_number": [
        "invoice number", "invoice no", "invoice #", "number",
        "numéro de facture", "numero de facture", "facture n°", "facture no",
        "رقم الفاتورة",
    ],
    "invoice_date": [
        "invoice date", "date", "date de facture", "تاريخ الفاتورة", "التاريخ",
    ],
    "due_date": [
        "due date", "payment due", "date d'échéance", "date d'echeance",
        "échéance", "echeance", "تاريخ الاستحقاق", "الاستحقاق",
    ],
    "supplier": [
        "supplier", "seller", "vendor", "fournisseur", "vendeur",
        "المورد", "البائع",
    ],
    "customer": [
        "customer", "client", "bill to", "billed to", "acheteur",
        "العميل", "الزبون", "المشتري",
    ],
    "subtotal": [
        "subtotal", "sub total", "amount before tax", "total ht",
        "montant ht", "sous-total", "sous total",
        "المبلغ قبل الضريبة", "المجموع الفرعي",
    ],
    "tax": [
        "tax", "vat", "tva", "tax amount", "montant tva",
        "الضريبة", "قيمة الضريبة",
    ],
    "total": [
        "total", "total amount", "amount due", "grand total", "total ttc",
        "montant total", "net à payer", "net a payer",
        "المبلغ الإجمالي", "الإجمالي", "المجموع",
    ],
    "currency": ["currency", "devise", "العملة"],
}

CURRENCY_ALIASES: dict[str, str] = {
    "dzd": "DZD", "da": "DZD", "دج": "DZD", "dinar": "DZD", "dinars": "DZD",
    "eur": "EUR", "€": "EUR", "euro": "EUR", "euros": "EUR",
    "usd": "USD", "$": "USD", "dollar": "USD", "dollars": "USD",
    "gbp": "GBP", "£": "GBP",
}
