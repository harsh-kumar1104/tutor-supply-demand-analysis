"""
03_significance.py
Does asking open tutors still matter once subject, region, time of day, month and offer load are held constant?
Logistic regression on first-wave results, with robust standard errors. A control for confounding, not a prediction model.
Run:  python python/03_significance.py
"""
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from db import query
OUT = Path(__file__).resolve().parents[1] / "analysis" / "query_results"
f = query("SELECT (filled AND offer_waves = 1)::int AS y, least(first_wave_open, 4) AS n_open, subject, region, time_block, to_char(month, 'MM') AS m, least(open_tutors, 40) AS open_tutors FROM mart.requests")
m = smf.logit("y ~ C(n_open) + C(subject) + C(region) + C(time_block) + C(m) + open_tutors", f).fit(disp=0, cov_type="HC1"); rows = []
for k in sorted(f.n_open.unique()):
    g = f.copy(); g["n_open"] = k; name = f"C(n_open)[T.{k}]"; ci = m.conf_int().loc[name] if k else (0, 0)
    rows.append(dict(open_tutors_in_first_five=k, requests=int((f.n_open == k).sum()), observed_pct=round(100 * f[f.n_open == k].y.mean(), 1), adjusted_pct=round(100 * m.predict(g).mean(), 1), odds_ratio=round(float(np.exp(m.params.get(name, 0))), 2), ci95_low=round(float(np.exp(ci[0])), 2), ci95_high=round(float(np.exp(ci[1])), 2)))
r = pd.DataFrame(rows); r.to_csv(OUT / "py01_adjusted_first_wave.csv", index=False); print(r.to_string(index=False)); print("odds ratio per extra tutor open in the market:", round(float(np.exp(m.params["open_tutors"])), 3))
