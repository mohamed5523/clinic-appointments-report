"""Business rules for one appointment row.

Each rule function returns a list of reason codes: empty when the rule passes.
"""

from loader import normalise_row
from config import (
    CLOSING_TIME,
    COMPLETED,
    CURRENCY,
    DEPARTMENTS,
    DURATION_SUFFIX,
    DURATIONS,
    MAX_DAYS,
    OPENING_TIME,
    PATIENT_PREFIX,
    SLOT_STATUSES,
    STATUSES,
    WEEK_END,
    WEEK_START,
)


def is_digits(text):
    """Return True when text is made only of the digits 0-9."""
    return text.isascii() and text.isdigit()


def id_problems(appointment_id, accepted_ids):
    """Check that the id exists and was not accepted before."""
    if appointment_id == "":
        return ["MISSING_ID"]
    if appointment_id in accepted_ids:
        return ["DUPLICATE_ID"]
    return []


def patient_ref_problems(patient_ref):
    """Check that patient_ref is the letter P followed by digits, like P007."""
    if patient_ref[:1] == PATIENT_PREFIX and is_digits(patient_ref[1:]):
        return []
    return ["BAD_PATIENT_REF"]


def doctor_problems(doctor):
    """Check that the doctor name is not empty."""
    return ["MISSING_DOCTOR"] if doctor == "" else []


def department_problems(department):
    """Check that the department is one the clinic has."""
    return [] if department in DEPARTMENTS else ["UNKNOWN_DEPARTMENT"]


def is_real_date(text):
    """Return True for a real calendar date written as YYYY-MM-DD."""
    parts = text.split("-")
    if [len(part) for part in parts] != [4, 2, 2] or not all(is_digits(part) for part in parts):
        return False
    month = int(parts[1])
    day = int(parts[2])
    return 1 <= month <= 12 and 1 <= day <= MAX_DAYS[month]


def date_problems(date):
    """Check the date format, then that it falls inside the report week."""
    if not is_real_date(date):
        return ["BAD_DATE"]
    # ISO dates have a fixed width, so comparing the strings compares the dates
    if not WEEK_START <= date <= WEEK_END:
        return ["DATE_OUTSIDE_WEEK"]
    return []


def is_real_time(text):
    """Return True for a 24-hour time written as HH:MM."""
    parts = text.split(":")
    if [len(part) for part in parts] != [2, 2] or not all(is_digits(part) for part in parts):
        return False
    return int(parts[0]) <= 23 and int(parts[1]) <= 59


def time_problems(time):
    """Check the time format, then that it is within opening hours."""
    if not is_real_time(time):
        return ["BAD_TIME"]
    if not OPENING_TIME <= time <= CLOSING_TIME:
        return ["OUTSIDE_HOURS"]
    return []


def parse_duration(text):
    """Return the duration in minutes as an int, removing a trailing 'min' first."""
    text = text.lower()
    if text.endswith(DURATION_SUFFIX):
        text = text[:-len(DURATION_SUFFIX)]
    return int(text.strip())


def duration_problems(text):
    """Check that the duration is a whole number from the allowed list."""
    try:
        duration = parse_duration(text)
    except ValueError:
        return ["BAD_DURATION"]
    return [] if duration in DURATIONS else ["BAD_DURATION"]


def status_problems(status):
    """Check that the status is one of the allowed statuses."""
    return [] if status in STATUSES else ["UNKNOWN_STATUS"]


def parse_fee(text):
    """Return the fee as a float after removing EGP (any case) and commas."""
    return float(text.upper().replace(CURRENCY, "").replace(",", "").strip())


def fee_problems(fee_text, status):
    """Check that the fee is a number, not negative, and above 0 when completed."""
    try:
        fee = parse_fee(fee_text)
    except ValueError:
        return ["BAD_FEE"]
    # written this way so 'nan' and 'inf' are rejected too
    if not 0 <= fee < float("inf"):
        return ["BAD_FEE"]
    if status == COMPLETED and fee == 0:
        return ["BAD_FEE"]
    return []


def slot_of(row):
    """Return the (doctor, date, time) tuple that a booking takes."""
    return (row["doctor"], row["date"], row["time"])


def booking_problems(row, booked_slots):
    """Check that a scheduled or completed row does not take a booked slot."""
    if row["status"] in SLOT_STATUSES and slot_of(row) in booked_slots:
        return ["DOUBLE_BOOKING"]
    return []


def find_problems(row, accepted_ids, booked_slots):
    """Return every reason code for one normalised row; an empty list means valid."""
    return (
        id_problems(row["appointment_id"], accepted_ids)
        + patient_ref_problems(row["patient_ref"])
        + doctor_problems(row["doctor"])
        + department_problems(row["department"])
        + date_problems(row["date"])
        + time_problems(row["time"])
        + duration_problems(row["duration_min"])
        + status_problems(row["status"])
        + fee_problems(row["fee_egp"], row["status"])
        + booking_problems(row, booked_slots)
    )


def convert_row(row):
    """Return a valid row with duration as an int and fee as a float."""
    clean_row = dict(row)
    clean_row["duration_min"] = parse_duration(row["duration_min"])
    clean_row["fee_egp"] = parse_fee(row["fee_egp"])
    return clean_row


def split_rows(loaded_rows):
    """Validate the rows in file order and return (valid_rows, rejected_rows).

    rejected_rows holds (line_number, appointment_id as it appeared, reason codes).
    """
    valid_rows = []
    rejected_rows = []
    accepted_ids = set()
    booked_slots = set()

    for line_number, raw_row in loaded_rows:
        row = normalise_row(raw_row)
        problems = find_problems(row, accepted_ids, booked_slots)
        if problems:
            rejected_rows.append((line_number, raw_row.get("appointment_id") or "", problems))
            continue
        valid_rows.append(convert_row(row))
        accepted_ids.add(row["appointment_id"])
        if row["status"] in SLOT_STATUSES:
            booked_slots.add(slot_of(row))

    return valid_rows, rejected_rows
