"""
07_build_dashboard.py
Writes dashboards/tutor_supply_dashboard.html, a single file that opens in any browser. Run:  python python/07_build_dashboard.py
"""
from pathlib import Path
import pandas as pd
from dash_util import build, cols
from db import query
ROOT = Path(__file__).resolve().parents[1]; QR = ROOT / "analysis/query_results"
q = query("""SELECT to_char(month, 'YYYY-MM') AS m, region AS r, subject AS s, slot_hour_local AS h, count(*) AS n, sum(filled::int) AS filled, sum((outcome = 'Moved to another time')::int) AS moved, sum((outcome LIKE 'Lost%')::int) AS lost, sum(open_tutors) AS open, sum(offers) AS offers,
  sum(offers_open) AS good, sum((NOT filled AND open_tutors > 0)::int) AS misso, """ + ", ".join(f"sum((least(first_wave_open, 3) = {k})::int) AS w{k}, sum((least(first_wave_open, 3) = {k} AND filled AND offer_waves = 1)::int) AS f{k}" for k in range(4)) + " FROM mart.requests GROUP BY 1, 2, 3, 4")
months, regions, subjects = sorted(q.m.unique()), list(q.r.value_counts().index), sorted(q.s.unique())
q["m"], q["r"], q["s"] = q.m.map(months.index), q.r.map(regions.index), q.s.map(subjects.index)
st, ft, de = (pd.read_csv(QR / f) for f in ("q06_who_gets_the_offers.csv", "q08_offer_fatigue.csv", "q13_lesson_concentration.csv"))
build(ROOT, "tutor_supply_dashboard.html", dict(cube=cols(q), months=months, mlabel=[pd.Timestamp(m + "-01").strftime("%b") for m in months], regions=regions, subjects=subjects,
    state=[dict(t=t, n=a.offers, share=a.share_pct, acc=a.accepted_pct, good=i == 2) for i, (t, a) in enumerate(zip(["Calendar closed", "Already teaching", "Open and free"], st.itertuples()))],
    fatigue=[dict(t=a.offers_in_last_7_days[2:], n=a.offers, acc=a.accepted_pct, miss=a.no_response_pct) for a in ft.itertuples()], decile=[dict(d=a.decile, share=a.share_pct, util=a.utilisation_pct, offers=a.offers_per_tutor_week) for a in de.itertuples()], rules=pd.read_csv(QR / "py02_rule_options.csv").to_dict("records")))
