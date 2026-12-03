"""Load the raw appointments CSV and normalise each row."""

import csv

from config import REQUIRED_COLUMNS


def check_header(fieldnames):
    """Raise ValueError naming any required column that is missing."""
    missing = [column for column in REQUIRED_COLUMNS if column not in (fieldnames or [])]
    if len(missing) == 1:
        raise ValueError(f"Required column missing: {missing[0]}")
    if missing:
        raise ValueError(f"Required columns missing: {', '.join(missing)}")


def normalise_row(raw_row):
    """Return a cleaned copy of a raw row; the raw row is not changed."""
    row = {}
    for column in REQUIRED_COLUMNS:
        value = raw_row.get(column)
        row[column] = value.strip() if isinstance(value, str) else ""

    row["status"] = row["status"].lower()
    row["department"] = row["department"].lower()
    row["doctor"] = " ".join(row["doctor"].split()).title()
    return row


def load_rows(path):
    """Read the CSV and return a list of (line_number, raw_row) tuples.

    Raises FileNotFoundError if the file does not exist and ValueError if a
    required column is missing.
    """
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames:
            # an export like "appointment_id, patient_ref" puts a space before each name
            reader.fieldnames = [name.strip().lower() for name in reader.fieldnames]
        check_header(reader.fieldnames)
        for raw_row in reader:
            rows.append((reader.line_num, raw_row))
    return rows
