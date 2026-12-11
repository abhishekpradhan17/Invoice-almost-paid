import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pytesseract import TesseractNotFoundError

from extractor import extract_text, extract_invoice_fields
from validator import validate_invoice


app = FastAPI(
    title="Invoice Verification System",
    description="Extract and verify supplier invoice details.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = Path(__file__).with_name("invoices.db")

ALLOWED_TYPES = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
}

MAX_FILE_SIZE = 10 * 1024 * 1024


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor TEXT,
                invoice_number TEXT,
                total REAL,
                uploaded_at TEXT
            )
        """)


initialize_database()


@app.get("/")
def home():
    return {"message": "Invoice Verification System is running"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "invoice-backend"
    }


@app.post("/invoices")
async def upload_invoice(file: UploadFile = File(...)):
    # Check file type.
    extension = ALLOWED_TYPES.get(file.content_type)

    if not extension:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG and PNG files are supported."
        )

    # Check file extension as well.
    if Path(file.filename or "").suffix.lower() != extension:
        raise HTTPException(
            status_code=400,
            detail="File extension does not match its content type."
        )

    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit."
        )

    try:
        text = extract_text(file_bytes, file.filename)
    except TesseractNotFoundError:
        raise HTTPException(
            status_code=422,
            detail=(
                "OCR software is not installed. "
                "Install Tesseract to process scanned documents."
            )
        )
    except Exception as error:
        raise HTTPException(
            status_code=422,
            detail=f"Could not read the invoice: {str(error)}"
        )

    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail="No readable text was found in this document."
        )

    invoice = extract_invoice_fields(text)

    # Check previously uploaded invoices before saving this record.
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT vendor, invoice_number FROM invoices"
        ).fetchall()

        existing_invoices = [
            {"vendor": row[0], "invoice_number": row[1]}
            for row in rows
        ]

        validation = validate_invoice(
            invoice,
            existing_invoices
        )

        cursor = connection.execute(
            """
            INSERT INTO invoices
            (vendor, invoice_number, total, uploaded_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                invoice["vendor"],
                invoice["invoice_number"],
                invoice["total"],
                datetime.now(timezone.utc).isoformat()
            )
        )

        invoice_id = cursor.lastrowid

    # Do not return the entire raw document text.
    invoice.pop("raw_text", None)

    return {
    "invoice_id": invoice_id,
    "filename": file.filename,
    "invoice": invoice,
    "validation": validation,
    "message": "Invoice extracted. Clerk review is required."
}
