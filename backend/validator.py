from decimal import Decimal, InvalidOperation


def normalize(value):
    """Normalize text for comparison."""
    if not value:
        return ""

    return " ".join(str(value).lower().split())


def to_decimal(value):
    """Convert an amount to Decimal safely."""
    if value is None:
        return None

    try:
        return Decimal(str(value).replace(",", "").replace("$", "").strip())
    except (InvalidOperation, ValueError):
        return None


def validate_invoice(invoice, existing_invoices=None):
    """
    Check invoice completeness, arithmetic and possible duplicates.

    A passing result means automated checks found no issues.
    It does not authorize payment.
    """

    existing_invoices = existing_invoices or []
    issues = []

    vendor = normalize(invoice.get("vendor"))
    invoice_number = normalize(invoice.get("invoice_number"))

    subtotal = to_decimal(invoice.get("subtotal"))
    tax = to_decimal(invoice.get("tax"))
    total = to_decimal(invoice.get("total"))

    # Check required information.
    if not vendor:
        issues.append("Vendor name could not be identified.")

    if not invoice_number:
        issues.append("Invoice number is missing.")

    if total is None:
        issues.append("Invoice total could not be identified.")

    # Check for invalid amounts.
    amounts = {
        "Subtotal": subtotal,
        "Tax": tax,
        "Total": total
    }

    for name, amount in amounts.items():
        if amount is not None and amount < 0:
            issues.append(f"{name} cannot be negative.")

    # Verify arithmetic when all amounts are available.
    if subtotal is not None and tax is not None and total is not None:
        expected_total = subtotal + tax

        if abs(expected_total - total) > Decimal("0.02"):
            issues.append(
                "Subtotal plus tax does not match the invoice total."
            )

    # Check for duplicate vendor and invoice number.
    if vendor and invoice_number:
        for existing in existing_invoices:
            existing_vendor = normalize(existing.get("vendor"))
            existing_number = normalize(existing.get("invoice_number"))

            if (
                vendor == existing_vendor
                and invoice_number == existing_number
            ):
                issues.append(
                    "Possible duplicate: this vendor and invoice number "
                    "already exist."
                )
                break

    return {
        "review_required": len(issues) > 0,
        "status": (
            "Needs human review"
            if issues
            else "Checks passed - clerk review required"
        ),
        "issues": issues,
        "payment_approved": False
    }
