# Invoice Verification Log

## 1. Testing Overview

The application was tested using six invoice scenarios, including digital PDFs, a repeated invoice and a scanned image.

The tests covered successful extraction, duplicate detection, incorrect totals, missing information and OCR processing.

All results were recorded from the locally running application.

### Testing Environment

- Operating System: Windows
- Python: 3.10.11
- Node.js: 24.13.1
- Frontend: React with Vite
- Backend: FastAPI
- Database: SQLite
- OCR Engine: Tesseract 5.4.0

## 2. Test Results

| Test | Invoice / Scenario | Expected Result | Actual Result |
|---|---|---|---|
| 1 | Sample digital PDF – INV-3337 | Extract invoice details and validate amounts | Details extracted successfully. Subtotal $85.00 + tax $8.50 matched total $93.50. |
| 2 | Same invoice uploaded again | Detect possible duplicate | Duplicate warning displayed for the matching vendor and invoice number. |
| 3 | Northstar Office Supplies – NS-2026-001 | Accept a correctly calculated invoice | Subtotal $100.00, tax $10.00 and total $110.00 extracted. Arithmetic check passed. |
| 4 | Green Valley Services – GV-2026-002 | Flag an incorrect total | Flagged because $200.00 + $20.00 does not equal the extracted total of $250.00. |
| 5 | Blue River Stationery – missing invoice number | Flag missing information | Vendor and amounts were extracted, but the missing invoice number was flagged for review. |
| 6 | Scanned image – Riverdale Office Supplies | Use OCR to extract invoice information | OCR extracted the invoice number, dates and amounts. The total was $110.00. No line items were identified. |

## 3. Issues Observed During Testing

### 3.1 Duplicate Invoice

The same invoice was uploaded twice. The second upload produced a possible duplicate warning.

This confirmed that the application checks the vendor name and invoice number rather than relying only on the invoice amount.

### 3.2 Incorrect Invoice Total

The Green Valley Services invoice contained an incorrect total.

The extracted subtotal was $200.00 and the tax was $20.00, but the total was $250.00. The validation logic identified the mismatch and requested human review.

### 3.3 Missing Invoice Number

The Blue River Stationery invoice did not contain an invoice number.

The application successfully extracted the other available information and flagged the missing field for review.

### 3.4 Scanned Invoice and OCR

The scanned Riverdale Office Supplies invoice was processed using Tesseract OCR.

The invoice number, dates and financial amounts were extracted correctly. However, OCR merged part of the vendor name:

- Actual vendor name: `Riverdale Office Supplies`
- Extracted vendor name: `Riverdale OfficeSupplies`

The application also failed to identify the line items from this scanned image.

This showed that OCR can introduce text recognition errors depending on image quality and document layout. These results need to be checked against the original invoice.

## 4. Additional Checks

The following checks were also completed:

- Backend health endpoint returned a healthy status.
- Frontend and backend communicated successfully during invoice uploads.
- PDF and image upload workflows were tested.
- Python backend files passed the syntax compilation check.
- Frontend ESLint check completed without errors.
- Frontend production build completed successfully.
- The application consistently returned `payment_approved` as `false` during the tested scenarios.

## 5. Known Testing Limitations

- Testing was performed using a small set of sample and synthetic invoices.
- Different vendor layouts may produce extraction errors.
- Handwritten invoices have not been tested.
- OCR accuracy depends on scan quality and document layout.
- The current line-item extraction supports only certain invoice layouts.
- Vendor name variations and formatting differences may affect duplicate detection.
- No real council accounting or payment system was available for integration testing.

## 6. Final Observation

The testing demonstrates that the prototype can extract common invoice information and identify several situations that require attention.

It can help a clerk notice missing information, incorrect totals and possible duplicate invoices. However, extraction and validation results are not a guarantee that an invoice is genuine or eligible for payment.

The application is designed to support human review, not replace it. The original invoice must always be checked before making a payment decision.