"""Weekly report calculations. These functions only calculate, they never print."""

from config import COMPLETED, DEPARTMENTS, NO_SHOW, REASON_CODES, STATUSES, WEEK_DATES


def count_by(rows, field):
    """Return a dictionary counting the rows per value of field."""
    counts = {}
    for row in rows:
        counts[row[field]] = counts.get(row[field], 0) + 1
    return counts


def reason_counts(rejected_rows):
    """Return how many rejected rows broke each rule, for every reason code."""
    counts = {code: 0 for code in REASON_CODES}
    for line_number, appointment_id, problems in rejected_rows:
        for code in problems:
            counts[code] = counts[code] + 1
    return counts


def appointments_per_date(valid_rows):
    """Return the number of valid appointments on each day of the week, zeros included."""
    per_date = count_by(valid_rows, "date")
    return {date: per_date.get(date, 0) for date in WEEK_DATES}


def completed_revenue(valid_rows):
    """Return completed revenue per department and the total, rounded to 2 decimals."""
    revenue = {department: 0.0 for department in sorted(DEPARTMENTS)}
    for row in valid_rows:
        if row["status"] == COMPLETED:
            revenue[row["department"]] = revenue[row["department"]] + row["fee_egp"]
    total = sum(revenue.values())
    revenue = {department: round(amount, 2) for department, amount in revenue.items()}
    return revenue, round(total, 2)


def busiest_date(per_date):
    """Return (date, count) for the date with most appointments, earliest date on a tie."""
    best_date = None
    best_count = 0
    for date in sorted(per_date):
        if per_date[date] > best_count:
            best_date = date
            best_count = per_date[date]
    return best_date, best_count


def no_show_rates(valid_rows):
    """Return the no-show rate per doctor in percent, or 'n/a' when it cannot be calculated."""
    rates = {}
    for doctor in sorted({row["doctor"] for row in valid_rows}):
        statuses = [row["status"] for row in valid_rows if row["doctor"] == doctor]
        no_show = statuses.count(NO_SHOW)
        attended_or_missed = statuses.count(COMPLETED) + no_show
        if attended_or_missed == 0:
            rates[doctor] = "n/a"
        else:
            rates[doctor] = round(no_show / attended_or_missed * 100, 1)
    return rates


def build_report(rows_read, valid_rows, rejected_rows):
    """Return every weekly report figure in one dictionary."""
    per_date = appointments_per_date(valid_rows)
    revenue, total_revenue = completed_revenue(valid_rows)
    status_counts = count_by(valid_rows, "status")
    date, count = busiest_date(per_date)
    return {
        "rows_read": rows_read,
        "valid_rows": len(valid_rows),
        "rejected_rows": len(rejected_rows),
        "reason_counts": reason_counts(rejected_rows),
        "appointments_per_date": per_date,
        "appointments_per_doctor": dict(sorted(count_by(valid_rows, "doctor").items())),
        "appointments_per_status": {status: status_counts.get(status, 0) for status in sorted(STATUSES)},
        "completed_revenue_egp": revenue,
        "completed_revenue_total_egp": total_revenue,
        "unique_patients": len({row["patient_ref"] for row in valid_rows}),
        "busiest_date": {"date": date or "n/a", "appointments": count},
        "no_show_rate_percent": no_show_rates(valid_rows),
        "reconciled": rows_read == len(valid_rows) + len(rejected_rows),
    }
