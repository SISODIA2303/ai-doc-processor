from src.logger import get_logger

logger = get_logger("validator")

def validate_result(result: dict, file_name: str) -> list[str]:
    """
    Validates extracted fields for correctness.
    Returns a list of validation error strings (empty if all good).
    """

    errors = []
    fields = result.get("extracted_fields", {})
    doc_type = result.get("doc_type", "unknown")

    # Check total_amount is numeric for invoices
    if doc_type == "invoice":
        amount = fields.get("total_amount")
        if amount is not None:
            try:
                float(amount)
            except (ValueError, TypeError):
                errors.append(f"total_amount is not numeric: {amount}")

        # Check date fields look like dates
        for date_field in ["invoice_date", "due_date"]:
            date_val = fields.get(date_field)
            if date_val is not None and not is_valid_date_string(date_val):
                errors.append(f"{date_field} does not look like a valid date: {date_val}")

    if doc_type == "contract":
        for date_field in ["effective_date", "termination_date"]:
            date_val = fields.get(date_field)
            if date_val is not None and not is_valid_date_string(date_val):
                errors.append(f"{date_field} does not look like a valid date: {date_val}")

    if errors:
        logger.warning(f"Validation issues in {file_name}: {errors}")
    else:
        logger.info(f"Validation passed for: {file_name}")

    return errors


def is_valid_date_string(value: str) -> bool:
    """
    Checks if a string looks like a recognizable date format.
    Accepts: YYYY-MM-DD, DD/MM/YYYY, MM-DD-YYYY, etc.
    """
    import re
    date_patterns = [
        r"\d{4}-\d{2}-\d{2}",        # 2024-01-10
        r"\d{2}/\d{2}/\d{4}",        # 10/01/2024
        r"\d{2}-\d{2}-\d{4}",        # 10-01-2024
        r"\w+ \d{1,2},? \d{4}",      # January 10, 2024
    ]
    for pattern in date_patterns:
        if re.search(pattern, str(value)):
            return True
    return False