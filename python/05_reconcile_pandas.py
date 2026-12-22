"""
05_reconcile_pandas.py
Independent check: rebuilds the headline figures from the raw files in pandas, without any SQL table.
The hard part, matching a UTC slot to a calendar kept in the tutor's own clock, is written a second time from scratch.
Run:  python python/05_reconcile_pandas.py
"""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; RAW, QR = ROOT / "data/raw", ROOT / "analysis/query_results"
R = pd.read_csv(RAW / "trial_requests_raw.csv.gz").drop_duplicates(); O = pd.read_csv(RAW / "tutor_offers_raw.csv.gz").drop_duplicates(); T = pd.read_csv(RAW / "tutors_raw.csv").drop_duplicates().set_index("tutor_id"); A = pd.read_csv(RAW / "tutor_availability_raw.csv").drop_duplicates(); L = pd.read_csv(RAW / "lessons_raw.csv.gz").drop_duplicates()
def hour(s): s = s.strip(); h = int(s.split(":")[0]); return h if not s.endswith("M") else h % 12 + (12 if s.endswith("PM") else 0)
grid = set()
for t, d, a, b in zip(A.tutor_id, A.weekday.str[:3], A.start_local, A.end_local):
    a, b = hour(a), hour(b); a, b = (b, a) if b != 0 and b < a else (a, b or 24); w = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].index(d); grid.update((t, w, h) for h in range(a, b))
R["slot"] = pd.to_datetime(R.preferred_start_utc, utc=True); O = O.merge(R[["request_id", "slot"]], on="request_id"); O["tz"] = O.tutor_id.map(T.timezone); parts = []
for z, g in O.groupby("tz"): loc = g.slot.dt.tz_convert(z); parts.append(pd.DataFrame({"tutor_id": g.tutor_id, "slot": g.slot, "d": loc.dt.weekday, "h": loc.dt.hour, "yes": g.response.str.strip().str.lower().isin(["accepted", "allotted"])}))
Q = pd.concat(parts); busy = set(zip(L.tutor_id, pd.to_datetime(L.start_utc, utc=True))); Q["open"] = [(t, d, h) in grid and (t, s) not in busy for t, d, h, s in zip(Q.tutor_id, Q.d, Q.h, Q.slot)]
fill = R.outcome.eq("Filled at requested time"); s1 = pd.read_csv(QR / "q01_monthly_fill.csv"); s6 = pd.read_csv(QR / "q06_who_gets_the_offers.csv"); s4 = pd.read_csv(QR / "q04_cost_of_a_miss.csv").set_index("outcome"); out = []
def add(k, a, b, tol=.051): out.append(dict(kpi=k, sql=b, pandas=round(float(a), 2), match=abs(a - b) <= tol))
m = R.requested_at_utc.str[:7]
for a in s1.itertuples(): add(f"requests {a.month}", (m == a.month).sum(), a.requests, 0); add(f"filled % {a.month}", 100 * fill[m == a.month].mean(), a.filled_pct)
add("offers to open and free tutors", Q.open.sum(), s6.offers[2], 0); add("accepted % when open", 100 * Q[Q.open].yes.mean(), s6.accepted_pct[2]); add("offers to closed or busy tutors", (~Q.open).sum(), s6.offers[:2].sum(), 0)
for k in s4.index: g = R[R.outcome == k]; add(f"requests: {k}", len(g), s4.requests[k], 0); add(f"customers %: {k}", 100 * g.became_customer.mean(), s4.became_customer_pct[k])
out = pd.DataFrame(out); out.to_csv(QR / "py04_sql_vs_pandas.csv", index=False); print(f"{out.match.sum()} of {len(out)} values match")
if not out.match.all(): print(out[~out.match]); sys.exit(1)
