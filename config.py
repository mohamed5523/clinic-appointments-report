"""Settings and named constants for ClinicCheck."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "appointments_raw.csv"
FIXTURE_FILE = BASE_DIR / "data" / "test_fixture.csv"
OUTPUT_DIR = BASE_DIR / "output"

WEEK_START = "2025-03-02"
WEEK_END = "2025-03-08"
WEEK_DATES = [
    "2025-03-02",
    "2025-03-03",
    "2025-03-04",
    "2025-03-05",
    "2025-03-06",
    "2025-03-07",
    "2025-03-08",
]

OPENING_TIME = "08:00"
CLOSING_TIME = "20:00"

REQUIRED_COLUMNS = [
    "appointment_id",
    "patient_ref",
    "doctor",
    "department",
    "date",
    "time",
    "duration_min",
    "status",
    "fee_egp",
]

COMPLETED = "completed"
NO_SHOW = "no_show"
DEPARTMENTS = {"general", "dental", "pediatrics", "cardiology"}
STATUSES = {"scheduled", COMPLETED, "cancelled", NO_SHOW}
SLOT_STATUSES = {"scheduled", COMPLETED}
DURATIONS = {15, 30, 45, 60}

PATIENT_PREFIX = "P"
DURATION_SUFFIX = "min"
CURRENCY = "EGP"

# February allows 29 because the rule only checks the format, not leap years
MAX_DAYS = {1: 31, 2: 29, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}

REASON_CODES = [
    "MISSING_ID",
    "DUPLICATE_ID",
    "BAD_PATIENT_REF",
    "MISSING_DOCTOR",
    "UNKNOWN_DEPARTMENT",
    "BAD_DATE",
    "DATE_OUTSIDE_WEEK",
    "BAD_TIME",
    "OUTSIDE_HOURS",
    "BAD_DURATION",
    "UNKNOWN_STATUS",
    "BAD_FEE",
    "DOUBLE_BOOKING",
]
