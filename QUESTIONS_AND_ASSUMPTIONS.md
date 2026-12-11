# The Invoice That Almost Got Paid

A small invoice extraction and verification tool built for a city council accounts-payable workflow.

The application allows a clerk to upload an invoice PDF or image, review extracted information, and identify possible issues before an invoice moves forward for manual approval.

The main idea is simple: **automated checks can help identify problems, but the final payment decision must remain with a human clerk.**

## Features

- Upload PDF, JPG and PNG invoices.
- Extract text from digital PDFs using PyMuPDF.
- Use Tesseract OCR for scanned PDF pages without selectable text and uploaded images.
- Extract vendor name, invoice number, invoice date and due date.
- Extract subtotal, tax and total amounts.
- Extract basic line-item information from supported invoice layouts.
- Check whether subtotal plus tax matches the invoice total.
- Identify possible duplicate invoices using normalized vendor name and invoice number.
- Display missing information and validation warnings.
- Keep the final payment decision with a human clerk.

## Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- CSS
- Lucide React

**Backend**
- Python 3.10+
- FastAPI
- PyMuPDF
- Pillow
- Pytesseract
- Tesseract OCR
- SQLite

## Project Structure

```text
invoice-almost-paid/
|
|-- backend/
|   |-- main.py
|   |-- extractor.py
|   |-- validator.py
|   |-- requirements.txt
|   |-- create_test_invoices.py
|   |-- test_invoices/
|
|-- frontend/
|   |-- public/
|   |-- src/
|   |   |-- App.jsx
|   |   |-- App.css
|   |   |-- index.css
|   |   |-- main.jsx
|   |-- index.html
|   |-- package.json
|   |-- package-lock.json
|
|-- QUESTIONS_AND_ASSUMPTIONS.md
|-- VERIFICATION_LOG.md
|-- README.md
|-- .gitignore
```

## Requirements

Before running the application, install:

- Python 3.10 or later
- Node.js and npm
- Tesseract OCR

Tesseract is a separate application and must be installed on the computer.

For Windows, one installation option is the UB Mannheim Tesseract build:

https://github.com/UB-Mannheim/tesseract/wiki

The default installation location used in this project is:

`C:\Program Files\Tesseract-OCR\tesseract.exe`

If Tesseract is installed elsewhere, update the configuration accordingly.

## Setup Instructions

### 1. Clone the repository

```powershell
git clone https://github.com/abhishekpradhan17/Invoice-almost-paid.git
cd invoice-almost-paid
```

### 2. Set up the backend

Open a terminal in the project root and run:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file inside the `backend` folder.

Add the Tesseract executable path:

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 3. Start the backend

While inside the `backend` folder with the virtual environment activated:

```powershell
uvicorn main:app --reload
```

The backend runs at:

`http://127.0.0.1:8000`

API documentation is available at:

`http://127.0.0.1:8000/docs`

Health check:

`http://127.0.0.1:8000/health`

### 4. Set up the frontend

Open a second terminal in the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local frontend URL provided by Vite, normally:

`http://localhost:5173`

Keep both frontend and backend servers running while using the application.

## How It Works

1. The clerk uploads an invoice through the frontend.
2. The frontend sends the file to the FastAPI backend.
3. The backend extracts text using PyMuPDF or Tesseract OCR.
4. Rule-based extraction identifies invoice details and line items.
5. The validator checks required information, invoice arithmetic and possible duplicates.
6. The extracted information and validation results are displayed for the clerk.
7. The clerk reviews the original invoice and decides what action should be taken.

## Validation Rules

### Required Information

The system checks whether the vendor name, invoice number and total can be identified.

### Amount Verification

When subtotal, tax and total are available, the system checks whether:

`Subtotal + Tax = Total`

A tolerance of $0.02 is allowed for small rounding differences.

### Duplicate Detection

The system compares normalized vendor names and invoice numbers against previously uploaded invoice records in the local SQLite database.

Normalization converts text to lowercase and collapses extra whitespace. It does not perform fuzzy matching, vendor alias matching or punctuation removal.

A matching vendor and invoice number is flagged as a possible duplicate. This is a warning for manual investigation, not proof that an invoice has already been paid.

### Human Review

Even when automated checks pass, the invoice still requires clerk review.

The application does not approve invoices, initiate payments or connect to a payment system.

## Design Decisions and Assumptions

- The prototype is designed for a single local clerk.
- English-language invoices are assumed.
- PDF, JPG and PNG formats are supported.
- The maximum upload size is 10 MB.
- The current amount extraction and display logic assumes dollar-formatted invoices (USD).
- Digital PDFs are processed using PyMuPDF.
- Scanned PDF pages without selectable text and uploaded images are processed using Tesseract OCR.
- The prototype is intended for readable, printed invoices. Handwritten or poor-quality scans may not be extracted reliably.
- Duplicate detection uses vendor name and invoice number.
- A possible duplicate is flagged for human verification.
- Subtotal and tax arithmetic is checked only when all three amounts are available.
- Uploaded invoice metadata is stored locally in SQLite.
- Invoice metadata remains in the local SQLite database. Automatic deletion and configurable retention periods are not implemented.
- Original uploaded document files are processed in memory and are not saved as permanent invoice files by the application.

Further questions and assumptions are documented in `QUESTIONS_AND_ASSUMPTIONS.md`.

## Testing and Verification

The application was checked using six invoice scenarios, including:

- A sample digital PDF invoice.
- A repeated upload to test duplicate detection.
- A valid invoice with matching amounts.
- An invoice with an incorrect total.
- An invoice with a missing invoice number.
- A scanned invoice image processed through OCR.

Additional checks included backend health, file uploads, Python syntax compilation, frontend linting and production build.

The observed results and limitations are recorded in `VERIFICATION_LOG.md`.

## Known Limitations

- Invoice extraction uses regular expressions and predefined text patterns rather than a trained invoice understanding model.
- Different invoice layouts may produce incomplete or incorrect results.
- OCR accuracy depends on scan quality and document readability.
- OCR may merge words or miss information.
- Line-item extraction supports only certain table layouts.
- Vendor name variations and aliases are not automatically matched.
- Duplicate detection does not check actual payment records.
- The prototype does not include user authentication, role-based permissions or a complete audit trail.
- SQLite is suitable for this local prototype but is not intended as a production multi-user database.
- The application has no integration with an accounting or payment system.
- The current validation checks do not establish whether an invoice is authentic.

All extracted information should be checked against the original document before any payment decision.

## Privacy and Security

- Invoice processing takes place locally in the backend.
- No external AI API is used to process invoice documents.
- Uploaded document contents are not permanently stored by the application.
- Invoice metadata is stored in a local SQLite database.
- The current project is a prototype and does not include production authentication or deployment security controls.

Real supplier documents should not be used with an untrusted deployment.

## AI Tools and Coding Assistance

**AI tool used: ChatGPT (OpenAI)**

ChatGPT was used as a coding assistant during the development of this project.

Its assistance included:

- Planning the application structure and choosing the frontend and backend approach.
- Generating and refining parts of the React frontend and Python backend.
- Explaining code and helping understand how different components work together.
- Debugging errors during development, particularly around invoice extraction and OCR.
- Improving validation logic and considering edge cases such as duplicate invoices and incorrect totals.
- Preparing sample test scenarios and reviewing their results.
- Improving project documentation, setup instructions and assumptions.

The generated suggestions were reviewed, tested and adjusted during implementation.

**Runtime AI usage:** The application does not use an external generative AI API. Invoice processing uses PyMuPDF, Tesseract OCR and deterministic Python rules.

ChatGPT assisted with development, but the final implementation, testing and understanding of the project remain the developer's responsibility.

## Project Status

This is an early working prototype demonstrating invoice extraction, basic verification and human-in-the-loop review for an accounts-payable workflow.