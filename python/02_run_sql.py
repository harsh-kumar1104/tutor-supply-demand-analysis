"""
02_run_sql.py
Runs the SQL files in order and saves each named query ("-- name: xyz") to analysis/query_results/xyz.csv.
Uses the psql command line, so no Python database driver is needed. The run stops if any validation check fails.
Connection: standard PGHOST / PGPORT / PGUSER / PGPASSWORD variables. Database: PGDATABASE or tutor_supply.

Run:  python python/02_run_sql.py
"""
import csv, os, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis" / "query_results"; OUT.mkdir(parents=True, exist_ok=True)
DB = os.environ.get("PGDATABASE", "tutor_supply")

def psql(*args, text=None):
    r = subprocess.run(["psql", "-X", "-q", "-d", DB, "-v", "ON_ERROR_STOP=1", *args], input=text, text=True, capture_output=True, cwd=ROOT,
                       env={**os.environ, "PGOPTIONS": "-c timezone=UTC -c client_min_messages=warning"})
    if r.returncode: sys.exit(f"SQL error\n{r.stderr}")
    return r.stdout

files = sorted((ROOT / "sql").glob("*.sql"))
for f in files:                                            # build scripts hold no named queries
    if "-- name: " not in f.read_text(): psql("-f", f"sql/{f.name}"); print("built   ", f.stem)
for f in files:
    for name, q in re.findall(r"-- name: (\w+)\n(.*?)(?=\n-- name: |\Z)", f.read_text(), flags=re.S):
        res = psql("--csv", text=q.strip().rstrip(";") + ";"); (OUT / f"{name}.csv").write_text(res)
        print(f"query    {name:42s}{max(res.count(chr(10)) - 1, 0):>5} rows")
bad = [r for r in csv.DictReader(open(OUT / "qa01_validation_checks.csv")) if r["result"] != "PASS"]
if bad: sys.exit(f"{len(bad)} validation checks FAILED: {bad}")
print("all validation checks passed")
