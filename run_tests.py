#!/usr/bin/env python3
"""Run the validation cases and record what was actually observed."""
import csv, subprocess, sys

CASES = [  # id, name, input, expected exit code, expected text
    ("T01", "Normal input", "data/practice-data.csv", 0, "TOTAL=24 NORMAL={n} ALARM={a} FAULT=0"),
    ("T02", "Empty input", "tests/inputs/synthetic_empty.csv", 2, "no data rows"),
    ("T03", "Constraint violation (value 150)", "tests/inputs/synthetic_range.csv", 1, "value outside 0-100"),
    ("T04", "Missing value", "tests/inputs/synthetic_missing.csv", 1, "missing value"),
    ("T05", "Boundary: value equals threshold", "tests/inputs/synthetic_equal.csv", 0, "NORMAL=1 ALARM=0 FAULT=0"),
]
with open("data/practice-data.csv", newline="") as f:
    rows = list(csv.DictReader(f))      # expected counts, derived independently
alarms = sum(int(r["value"]) > int(r["threshold"]) for r in rows)

report = []
for tid, name, path, code, text in CASES:
    text = text.format(n=len(rows) - alarms, a=alarms)
    out = "output/results.csv" if tid == "T01" else f"tests/evidence/{tid}.csv"
    p = subprocess.run([sys.executable, "simulator.py", path, "-o", out], capture_output=True, text=True)
    log = p.stdout + p.stderr
    evidence = f"tests/evidence/{tid}.log"
    with open(evidence, "w") as f:
        f.write(f"$ python simulator.py {path} -o {out}\n{log}exit code: {p.returncode}\n")
    ok = p.returncode == code and text in log
    last = log.strip().splitlines()[-1]
    seen = last if text in last else next((l for l in log.splitlines() if text in l), last)
    report.append([tid, name, f"exit {code}; {text}", f"exit {p.returncode}; {seen}",
                   "PASS" if ok else "FAIL", evidence])
    print(tid, "PASS" if ok else "FAIL", "-", seen)

with open("validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(report)
sys.exit(any(r[4] == "FAIL" for r in report))
