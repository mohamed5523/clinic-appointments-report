# ClinicCheck Weekly Appointments Validator

ClinicCheck is a command-line tool in pure Python (standard library only: csv, json and pathlib) for a small multi-doctor clinic. It reads the messy weekly booking export `data/appointments_raw.csv`, cleans every value, checks each appointment against the clinic's rules, and writes a clean CSV, a rejected CSV that lists every broken rule per row, and a weekly report as text and JSON. The report numbers are checked against results calculated by hand on a small test fixture.

**All data in this repository is synthetic.** The doctors, patient references and appointments are made up for practice. There are no real patients, names, phone numbers or records anywhere in the project or its history.

## Setup and run

Python 3.12 (the ds-course environment), nothing to install. Activate the environment with `conda activate ds-course` (Miniforge Prompt on Windows, Terminal on macOS and Linux), then from the `clinic-appointments-report` folder:

| | Windows | macOS / Linux |
|---|---|---|
| Run the tool | `python main.py` | `python3 main.py` |
| Run the checks | `python check_report.py` | `python3 check_report.py` |

The paths are built from the location of the code, so `python clinic-appointments-report/main.py` from the parent folder gives the same files. The tool never changes `data/appointments_raw.csv`. It writes to `output/` (created if missing, ignored by Git); a copy of one run is kept in `sample_output/`.

If the raw file is missing, or a required column is missing from its header, the tool prints one message such as `Required column missing: fee_egp` and stops without a traceback.

## Project structure

```
clinic-appointments-report/
  main.py            runs the whole workflow
  config.py          paths, report week, opening hours and all allowed values
  loader.py          reads the CSV, checks the header and normalises each row
  validation.py      one function per rule, plus the duplicate id and double booking tracking
  reporting.py       calculates the weekly report figures
  writer.py          writes the clean CSV, the rejected CSV and the report files
  check_report.py    PASS/FAIL checks on data/test_fixture.csv
  data/
    appointments_raw.csv   40 synthetic rows
    test_fixture.csv       14 synthetic rows for the checks
  sample_output/           the four output files from one run
```

## Validation rules

The report week is 2025-03-02 to 2025-03-08 (set in config.py). Every text value is cleaned first: spaces removed from the ends, status and department lower-cased, doctor names title-cased with single spaces.

| Rule | Reason code | Example of a bad value |
|---|---|---|
| appointment_id is required | MISSING_ID | empty |
| appointment_id is not already accepted | DUPLICATE_ID | a second A001 after A001 was accepted |
| patient_ref is P followed by digits | BAD_PATIENT_REF | `PX12`, `12`, `p007` |
| doctor is required | MISSING_DOCTOR | empty |
| department is general, dental, pediatrics or cardiology | UNKNOWN_DEPARTMENT | `surgery` |
| date is a real date in YYYY-MM-DD | BAD_DATE | `2025-02-30`, `04/03/2025` |
| date is inside the report week | DATE_OUTSIDE_WEEK | `2025-03-01`, `2025-03-09` |
| time is HH:MM in 24-hour format | BAD_TIME | `9:30`, `14.30` |
| start time is between 08:00 and 20:00 | OUTSIDE_HOURS | `07:59`, `20:01` |
| duration is 15, 30, 45 or 60 (a trailing `min` is removed) | BAD_DURATION | `20`, `half hour` |
| status is scheduled, completed, cancelled or no_show | UNKNOWN_STATUS | `done` |
| fee converts to a number (after removing EGP and commas), is not negative, and is above 0 when completed | BAD_FEE | `-50`, `0` on a completed row |
| the doctor is not already booked at the same date and time | DOUBLE_BOOKING | a second scheduled or completed row on a booked slot |

A row can break several rules. All of its codes are written to the rejected file, separated by semicolons, with the row's line number in the raw file (the header is line 1) and its appointment_id as it appeared. The first valid occurrence of an id is kept. Only scheduled and completed rows take a slot or get DOUBLE_BOOKING; cancelled and no_show rows never block a slot.

## Reconciliation rule

Every raw row ends up in exactly one of the two output files, so rows read must equal valid rows plus rejected rows. The last line of the report shows this check, and the tool prints a warning if it ever fails.

## Sample weekly report

From `sample_output/weekly_report.txt`:

```
ClinicCheck weekly report (2025-03-02 to 2025-03-08)

Rows read: 40
Valid rows: 19
Rejected rows: 21
Unique patients: 18
Busiest date: 2025-03-06 (5 appointments)

Rejection reasons:
  MISSING_ID: 1
  DUPLICATE_ID: 1
  BAD_PATIENT_REF: 2
  MISSING_DOCTOR: 1
  UNKNOWN_DEPARTMENT: 2
  BAD_DATE: 1
  DATE_OUTSIDE_WEEK: 3
  BAD_TIME: 3
  OUTSIDE_HOURS: 2
  BAD_DURATION: 2
  UNKNOWN_STATUS: 2
  BAD_FEE: 4
  DOUBLE_BOOKING: 2

Appointments per date:
  2025-03-02: 4
  2025-03-03: 4
  2025-03-04: 0
  2025-03-05: 2
  2025-03-06: 5
  2025-03-07: 2
  2025-03-08: 2

Appointments per doctor:
  Hany Fouad: 5
  Mona Saeed: 4
  Omar Adel: 4
  Sara Nabil: 4
  Yasmin Kamal: 2

Appointments per status:
  cancelled: 1
  completed: 11
  no_show: 4
  scheduled: 3

Completed revenue (EGP):
  cardiology: 4800.00
  dental: 2650.50
  general: 400.00
  pediatrics: 500.00
  total: 8350.50

No-show rate per doctor:
  Hany Fouad: 25.0%
  Mona Saeed: 0.0%
  Omar Adel: 33.3%
  Sara Nabil: 50.0%
  Yasmin Kamal: 0.0%

Rows read 40 = valid 19 + rejected 21 (OK)
```

Revenue counts only completed appointments. The no-show rate is no_show / (completed + no_show) per doctor, rounded to 1 decimal, and `n/a` when a doctor has neither. On a tie, the busiest date is the earliest one.

## Hand-verified checks

`data/test_fixture.csv` has 14 rows designed so that every reason code appears at least once. It includes the first and last day of the week and the days just outside it, the times 08:00, 07:59, 20:00 and 20:01, a completed row with fee 0, the row 2025-02-30 with status `done`, a row that breaks seven rules, a duplicate id whose first copy was itself invalid, a double booking, and a cancelled row that does not block its slot.

The expected results were written by hand in the comment block at the top of `check_report.py` before the code existed. The script runs the tool's functions on the fixture and prints PASS or FAIL for each check. Current result: **14 of 14 checks passed**.

I also tested a header-only file (0 rows, every date listed with 0, no-show rate `n/a`, no division by zero), a missing file, a missing column, and runs from two folders and twice in a row (identical output files).

## Debugging note

When I tested a header written with a space after each comma (`appointment_id, patient_ref, ...`), the tool said that almost every required column was missing, even though they were all there. I set a breakpoint on the `check_header` call in loader.py and printed `reader.fieldnames` in the Python debugger: every name after the first started with a space, for example `' fee_egp'`. I fixed it by stripping and lower-casing the header names before the check, and that file now gives exactly the same result as the normal one.

## AI use

I used Claude while building this project. Only the synthetic data in this repository was shared, never real patient data. I verified the results by running check_report.py against the values calculated by hand and by testing each rule function with good, bad, empty and boundary values.
