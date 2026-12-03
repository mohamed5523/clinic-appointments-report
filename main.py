"""ClinicCheck: validate the weekly appointments file and write the report."""

from config import DATA_FILE, OUTPUT_DIR
from loader import load_rows
from reporting import build_report
from validation import split_rows
from writer import reconciliation_line, write_clean, write_rejected, write_report


def main():
    """Read the raw file, validate every row and write the four output files."""
    try:
        loaded_rows = load_rows(DATA_FILE)
    except FileNotFoundError:
        print(f"Data file not found: {DATA_FILE.relative_to(DATA_FILE.parent.parent)}")
        return
    except ValueError as error:
        print(error)
        return

    valid_rows, rejected_rows = split_rows(loaded_rows)
    report = build_report(len(loaded_rows), valid_rows, rejected_rows)

    OUTPUT_DIR.mkdir(exist_ok=True)
    write_clean(OUTPUT_DIR / "clean_appointments.csv", valid_rows)
    write_rejected(OUTPUT_DIR / "rejected_appointments.csv", rejected_rows)
    write_report(OUTPUT_DIR / "weekly_report.txt", OUTPUT_DIR / "weekly_report.json", report)

    print(reconciliation_line(report))
    if not report["reconciled"]:
        print("Warning: valid + rejected does not equal rows read")
    print("Output written to the output folder")


if __name__ == "__main__":
    main()
