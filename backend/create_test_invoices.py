"""Generate sample PDF invoices for testing the invoice verification system."""

from pathlib import Path
import pymupdf

OUTPUT_DIR = Path(__file__).parent / "test_invoices"
OUTPUT_DIR.mkdir(exist_ok=True)

invoices = [
    {
        "filename": "test_03_valid_invoice.pdf",
        "content": """INVOICE

From:
Northstar Office Supplies

Invoice Number
NS-2026-001

Invoice Date
December 10, 2026

Due Date
January 10, 2027

Total Due
$110.00

To:
City Council

Hrs/Qty
Service
Rate/Price
Adjust
Sub Total
2
Printer Paper
$50.00
0.00%
$100.00

Sub Total
$100.00

Tax
$10.00

Total
$110.00"""
    },
    {
        "filename": "test_04_incorrect_total.pdf",
        "content": """INVOICE

From:
Green Valley Services

Invoice Number
GV-2026-002

Invoice Date
December 9, 2026

Due Date
January 9, 2027

Total Due
$250.00

To:
City Council

Hrs/Qty
Service
Rate/Price
Adjust
Sub Total
1
Maintenance Service
$200.00
0.00%
$200.00

Sub Total
$200.00

Tax
$20.00

Total
$250.00"""
    },
    {
        "filename": "test_05_missing_number.pdf",
        "content": """INVOICE

From:
Blue River Stationery

Invoice Date
December 8, 2026

Due Date
January 8, 2027

Total Due
$55.00

To:
City Council

Hrs/Qty
Service
Rate/Price
Adjust
Sub Total
1
Office Supplies
$50.00
0.00%
$50.00

Sub Total
$50.00

Tax
$5.00

Total
$55.00"""
    }
]

for invoice in invoices:
    document = pymupdf.open()
    page = document.new_page()

    page.insert_textbox(
        pymupdf.Rect(50, 50, 550, 750),
        invoice["content"],
        fontsize=11,
        lineheight=1.5,
    )

    output_path = OUTPUT_DIR / invoice["filename"]
    document.save(output_path)
    document.close()

    print(f"Created: {output_path.name}")

print("\nAll test invoices created successfully.")
