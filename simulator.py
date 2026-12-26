#!/usr/bin/env python3
"""Simulated sensor-monitor firmware: read a sample, validate it, update state."""
import argparse, csv, math, sys
from datetime import datetime

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
SENSORS = {"voltage", "current", "temperature"}
LOW, HIGH = 0.0, 100.0          # assumed valid range for value and threshold
OUT_FIELDS = FIELDS + ["state", "event", "error"]


def read_samples(path):
    """Simulated sensor read: yield one CSV row at a time."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("empty file or missing columns: " + ", ".join(missing))
        yield from reader


def validate(row):
    """Return a list of problems. Missing values are never filled in."""
    errors = [f"missing {c}" for c in FIELDS if not (row.get(c) or "").strip()]
    if errors:
        return errors
    if row["sensor"] not in SENSORS:
        errors.append(f"unknown sensor '{row['sensor']}'")
    try:
        datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append("bad timestamp")
    for c in ("value", "threshold"):
        try:
            number = float(row[c])
        except ValueError:
            errors.append(f"{c} is not a number")
            continue
        if not math.isfinite(number) or not LOW <= number <= HIGH:
            errors.append(f"{c} outside {LOW:g}-{HIGH:g}")
    return errors


def step(row, states):
    """One firmware cycle. states holds the last valid state of each sensor."""
    errors = validate(row)
    if errors:                   # a bad read does not change the stored state
        return "FAULT", "READ_REJECTED", "; ".join(errors)
    new = "ALARM" if float(row["value"]) > float(row["threshold"]) else "NORMAL"
    old = states.get(row["sensor"], "NORMAL")   # every sensor starts NORMAL
    states[row["sensor"]] = new
    event = "" if new == old else ("ALARM_ON" if new == "ALARM" else "ALARM_CLEAR")
    return new, event, ""


def run(input_path, output_path):
    states, results = {}, []
    for row in read_samples(input_path):
        state, event, error = step(row, states)
        results.append({**{c: row.get(c) for c in FIELDS},
                        "state": state, "event": event, "error": error})
    if not results:
        raise ValueError("no data rows")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, OUT_FIELDS)
        writer.writeheader()
        writer.writerows(results)
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("-o", "--output", default="output/results.csv")
    args = p.parse_args()
    try:
        results = run(args.input, args.output)
    except (OSError, ValueError, csv.Error) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    for r in results:
        print(f"{r['sample_id']} {r['sensor']:<11} value={r['value']:<4} "
              f"threshold={r['threshold']:<4} {r['state']:<6} {r['event']} {r['error']}".rstrip())
    count = {s: sum(r["state"] == s for r in results) for s in ("NORMAL", "ALARM", "FAULT")}
    print(f"TOTAL={len(results)} " + " ".join(f"{k}={v}" for k, v in count.items()))
    return 1 if count["FAULT"] else 0


if __name__ == "__main__":
    sys.exit(main())
