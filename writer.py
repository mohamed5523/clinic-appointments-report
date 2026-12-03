"""Write the clean, rejected and report files."""

import csv
import json

from config import REQUIRED_COLUMNS, WEEK_END, WEEK_START


def write_clean(path, valid_rows):
    """Write the valid rows with normalised values and the fee to 2 decimals."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(REQUIRED_COLUMNS)
        for row in valid_rows:
            values = [row[column] for column in REQUIRED_COLUMNS]
            values[-1] = f"{row['fee_egp']:.2f}"
            writer.writerow(values)


def write_rejected(path, rejected_rows):
    """Write each rejected row's line number, original id and reason codes."""
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["row_number", "appointment_id", "reasons"])
        for line_number, appointment_id, problems in rejected_rows:
            writer.writerow([line_number, appointment_id, ";".join(problems)])


def reconciliation_line(report):
    """Return the line that checks rows read = valid + rejected."""
    result = "OK" if report["reconciled"] else "WARNING: counts do not match"
    return (
        f"Rows read {report['rows_read']} = valid {report['valid_rows']}"
        f" + rejected {report['rejected_rows']} ({result})"
    )


def section(title, values, suffix=""):
    """Return the lines of one titled section, one 'name: value' line per item."""
    lines = ["", title]
    if not values:
        lines.append("  n/a")
    for name, value in values.items():
        lines.append(f"  {name}: {value}{suffix if value != 'n/a' else ''}")
    return lines


def report_text(report):
    """Return the weekly report as readable text."""
    busiest = report["busiest_date"]
    busiest_text = "n/a" if busiest["date"] == "n/a" else f"{busiest['date']} ({busiest['appointments']} appointments)"
    revenue = {name: f"{amount:.2f}" for name, amount in report["completed_revenue_egp"].items()}
    revenue["total"] = f"{report['completed_revenue_total_egp']:.2f}"

    lines = [
        f"ClinicCheck weekly report ({WEEK_START} to {WEEK_END})",
        "",
        f"Rows read: {report['rows_read']}",
        f"Valid rows: {report['valid_rows']}",
        f"Rejected rows: {report['rejected_rows']}",
        f"Unique patients: {report['unique_patients']}",
        f"Busiest date: {busiest_text}",
    ]
    lines += section("Rejection reasons:", report["reason_counts"])
    lines += section("Appointments per date:", report["appointments_per_date"])
    lines += section("Appointments per doctor:", report["appointments_per_doctor"])
    lines += section("Appointments per status:", report["appointments_per_status"])
    lines += section("Completed revenue (EGP):", revenue)
    lines += section("No-show rate per doctor:", report["no_show_rate_percent"], "%")
    lines += ["", reconciliation_line(report)]
    return "\n".join(lines) + "\n"


def write_report(text_path, json_path, report):
    """Write the report as a text file and as JSON."""
    with open(text_path, "w", encoding="utf-8") as file:
        file.write(report_text(report))
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
