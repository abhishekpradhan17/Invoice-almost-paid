import io
import os
import re
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image
from dotenv import load_dotenv

# Load local OCR configuration if available.
load_dotenv(Path(__file__).with_name(".env"))

tesseract_path = os.getenv("TESSERACT_CMD")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract text from PDF or image documents."""

    extension = filename.lower().rsplit(".", 1)[-1]

    if extension == "pdf":
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        pages = []

        for page in document:
            page_text = page.get_text().strip()

            if page_text:
                pages.append(page_text)
            else:
                image_bytes = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2)
                ).tobytes("png")

                image = Image.open(io.BytesIO(image_bytes))
                pages.append(pytesseract.image_to_string(image))

        document.close()
        return "\n".join(pages)

    image = Image.open(io.BytesIO(file_bytes))
    return pytesseract.image_to_string(image)


def get_labeled_value(text, label_pattern):
    """Find a value appearing beside or below a label."""

    pattern = (
        rf"(?im)^\s*(?:{label_pattern})\s*[:#-]?\s*"
        rf"(?:\n\s*)?([^\n]+)"
    )

    match = re.search(pattern, text)

    if match:
        value = match.group(1).strip()

        if value and not re.match(
            r"^(from|to|invoice number|invoice date|due date)$",
            value,
            re.IGNORECASE
        ):
            return value

    return None



def get_amount(text, labels):
    """Find the last matching financial label and its amount."""

    lines = text.splitlines()

    for label in labels:
        matching_indexes = [
            index
            for index, line in enumerate(lines)
            if re.fullmatch(
                rf"\s*{label}\s*:?\s*",
                line,
                re.IGNORECASE
            )
        ]

        # The final Sub Total is generally the actual invoice subtotal.
        for index in reversed(matching_indexes):
            for candidate in lines[index:index + 4]:
                match = re.search(
                    r"\$\s*([\d,]+\.\d{2})",
                    candidate
                )

                if match:
                    return float(match.group(1).replace(",", ""))

    return None



def extract_line_items(text):
    """Extract basic line items from invoice table text."""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    start = None

    for index, line in enumerate(lines):
        if re.search(r"hrs\s*/?\s*qty", line, re.IGNORECASE):
            start = index + 1
            break

    if start is None:
        return []

    items = []
    index = start

    while index < len(lines):
        # Skip table headings until a quantity is found.
        quantity_match = re.fullmatch(
            r"(\d+(?:\.\d+)?)",
            lines[index]
        )

        if not quantity_match:
            index += 1
            continue

        quantity = float(quantity_match.group(1))
        index += 1

        description_parts = []
        amounts = []

        while index < len(lines):
            line = lines[index]

            if re.match(r"^sub\s*total", line, re.IGNORECASE):
                break

            # A new quantity indicates another line item.
            if re.fullmatch(r"\d+(?:\.\d+)?", line):
                break

            money = re.search(
                r"\$\s*([\d,]+\.\d{2})",
                line
            )

            if money:
                amounts.append(
                    float(money.group(1).replace(",", ""))
                )
            elif not re.search(r"\d+(?:\.\d+)?%", line):
                description_parts.append(line)

            index += 1

        if amounts and description_parts:
            items.append({
                "description": " - ".join(description_parts),
                "quantity": quantity,
                "rate": amounts[0],
                "amount": amounts[-1]
            })

        if index < len(lines) and re.match(
            r"^sub\s*total", lines[index], re.IGNORECASE
        ):
            break

    return items


def extract_invoice_fields(text: str) -> dict:
    """Extract common invoice fields using transparent rules."""

    vendor = get_labeled_value(
        text,
        r"From"
    )

    invoice_number = get_labeled_value(
        text,
        r"Invoice\s*(?:Number|No\.?|#|ID)"
    )

    invoice_date = get_labeled_value(
        text,
        r"Invoice\s*Date|Date\s*of\s*Invoice"
    )

    due_date = get_labeled_value(
        text,
        r"Due\s*Date|Payment\s*Due"
    )

    subtotal = get_amount(
        text,
        [r"Sub\s*Total"]
    )

    tax = get_amount(
        text,
        [r"Tax", r"Sales\s*Tax"]
    )

    total = get_amount(
        text,
        [
            r"Total\s*Due",
            r"Grand\s*Total",
            r"Invoice\s*Total",
            r"Total"
        ]
    )

    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "line_items": extract_line_items(text),
        "raw_text": text
    }
