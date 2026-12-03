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


def load_rows(path):
    """Read the CSV and return a list of (line_number, raw_row) tuples.

    Raises FileNotFoundError if the file does not exist and ValueError if a
    required column is missing.
    """
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        check_header(reader.fieldnames)
        for raw_row in reader:
            rows.append((reader.line_num, raw_row))
    return rows
