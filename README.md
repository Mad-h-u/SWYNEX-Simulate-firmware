# SWYNEX Task 2: Simulate firmware (sensor monitor)

A Python simulation of firmware that reads one sample at a time, validates it and applies threshold state logic. All data is **synthetic**. No hardware is used.

## Run
Needs Python 3 (tested on 3.12.3), standard library only. Run from this folder:

    python simulator.py data/practice-data.csv
    python run_tests.py

## Workflow
`data/practice-data.csv` (original, unchanged) → read → validate → compare → `output/results.csv`

The output keeps the 6 input fields and adds `state`, `event` and `error`.

## State logic
| Condition | State |
|---|---|
| value > threshold | ALARM |
| value <= threshold | NORMAL |
| invalid or missing input | FAULT |

Each sensor keeps its own state, starting at NORMAL. `ALARM_ON` and `ALARM_CLEAR` are logged only when it changes. A rejected row logs `READ_REJECTED` and leaves the stored state as it was.

Exit codes: 0 = success, 1 = at least one row rejected, 2 = input unreadable, empty or missing columns.

## Result on the practice data
24 samples: 11 NORMAL, 13 ALARM, 0 FAULT.

## Validation
`validation-results.csv` records expected and observed results for 5 cases, with logs in `tests/evidence/`. Files in `tests/inputs/` are synthetic examples made for testing.

## Assumptions
- `value` and `threshold` must be within 0–100. This is my own constraint; the supplied files give no units or range.
- A value equal to the threshold is NORMAL.
- Rows are processed in file order.
- `status` (open/pending/closed) has no defined meaning, so it is preserved but not used.
- No preceding task output was used; the baseline was rebuilt from the supplied input.

## Limitations
- No real timing, interrupts, ADC or hardware drivers.
- No hysteresis or debouncing, so a noisy signal near the threshold could toggle the alarm.
- Duplicate IDs and out-of-order timestamps are not detected.
