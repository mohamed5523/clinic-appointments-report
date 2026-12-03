"""Hand-verified checks on data/test_fixture.csv.

Expected results, calculated by hand from the fixture before writing the code
(report week 2025-03-02 to 2025-03-08, row numbers are file lines, header is line 1):

line 2  A001  valid      completed, cardiology, fee 1,200 -> 1200.00
line 3  A002  valid      scheduled, week end 2025-03-08 at 20:00
line 4  A003  rejected   DATE_OUTSIDE_WEEK (03-01), OUTSIDE_HOURS (07:59)
line 5  A004  rejected   DATE_OUTSIDE_WEEK (03-09), OUTSIDE_HOURS (20:01)
line 6  A005  rejected   BAD_DATE (02-30), UNKNOWN_STATUS (done)
line 7  ''    rejected   MISSING_ID, BAD_PATIENT_REF, MISSING_DOCTOR, UNKNOWN_DEPARTMENT,
                         BAD_TIME, BAD_DURATION, BAD_FEE (completed with fee 0)
line 8  A001  rejected   DUPLICATE_ID
line 9  A005  valid      the first A005 was rejected, so this one is not a duplicate
line 10 A009  rejected   DOUBLE_BOOKING (Hany Fouad, 2025-03-02, 08:00 is taken by A001)
line 11 A010  valid      cancelled
line 12 A011  valid      same slot as the cancelled A010, which does not block it
line 13 A012  rejected   BAD_FEE (completed with EGP 0)
line 14 A013  valid      completed, dental, 450.50
line 15 A014  valid      no_show, ' mona   saeed ' becomes Mona Saeed

Rows read 14 = valid 7 + rejected 7
Reason counts: DATE_OUTSIDE_WEEK 2, OUTSIDE_HOURS 2, BAD_FEE 2, every other code 1
Completed revenue: cardiology 1200.00 + general 200.00 + dental 450.50 + pediatrics 0.00 = 1850.50
No-show rate Mona Saeed: 1 no_show / (1 completed + 1 no_show) = 50.0%
No-show rate Sara Nabil: no completed and no no_show rows -> n/a
Unique patients: P001, P002, P007, P009, P010, P012 = 6
Busiest date: 2025-03-04 with 2 appointments (A010 and A011)
"""

from config import FIXTURE_FILE
from loader import load_rows
from reporting import build_report
from validation import split_rows

EXPECTED_REASONS = {
    "MISSING_ID": 1,
    "DUPLICATE_ID": 1,
    "BAD_PATIENT_REF": 1,
    "MISSING_DOCTOR": 1,
    "UNKNOWN_DEPARTMENT": 1,
    "BAD_DATE": 1,
    "DATE_OUTSIDE_WEEK": 2,
    "BAD_TIME": 1,
    "OUTSIDE_HOURS": 2,
    "BAD_DURATION": 1,
    "UNKNOWN_STATUS": 1,
    "BAD_FEE": 2,
    "DOUBLE_BOOKING": 1,
}
EXPECTED_REVENUE = {"cardiology": 1200.00, "dental": 450.50, "general": 200.00, "pediatrics": 0.00}


def check(label, actual, expected, results):
    """Print PASS or FAIL for one comparison and remember the result."""
    passed = actual == expected
    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {label}: expected {expected}, got {actual}")


def main():
    """Run the tool's functions on the fixture and compare with the hand-calculated values."""
    loaded_rows = load_rows(FIXTURE_FILE)
    valid_rows, rejected_rows = split_rows(loaded_rows)
    report = build_report(len(loaded_rows), valid_rows, rejected_rows)
    codes_by_line = {line: problems for line, appointment_id, problems in rejected_rows}
    results = []

    check("rows read", report["rows_read"], 14, results)
    check("valid rows", report["valid_rows"], 7, results)
    check("rejected rows", report["rejected_rows"], 7, results)
    check("rejected lines", sorted(codes_by_line), [4, 5, 6, 7, 8, 10, 13], results)
    check("reason counts", report["reason_counts"], EXPECTED_REASONS, results)
    check("2025-02-30 with status done (line 6)", codes_by_line.get(6), ["BAD_DATE", "UNKNOWN_STATUS"], results)
    check("row breaking seven rules (line 7)", len(codes_by_line.get(7, [])), 7, results)
    check("completed revenue per department", report["completed_revenue_egp"], EXPECTED_REVENUE, results)
    check("completed revenue total", report["completed_revenue_total_egp"], 1850.50, results)
    check("no-show rate Mona Saeed", report["no_show_rate_percent"].get("Mona Saeed"), 50.0, results)
    check("no-show rate Sara Nabil", report["no_show_rate_percent"].get("Sara Nabil"), "n/a", results)
    check("unique patients", report["unique_patients"], 6, results)
    check("busiest date", report["busiest_date"]["date"], "2025-03-04", results)
    check("reconciliation", report["reconciled"], True, results)

    print(f"\n{results.count(True)} of {len(results)} checks passed")


if __name__ == "__main__":
    main()
