# ClinicCheck Weekly Appointments Validator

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

A row can break several rules. All of its codes are written to the rejected file. Cancelled and no_show rows never block a slot.
