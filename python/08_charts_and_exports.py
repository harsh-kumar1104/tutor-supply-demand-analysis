"""
08_charts_and_exports.py
Static charts for the README and report, and the processed tables for BI tools. Run last:  python python/08_charts_and_exports.py
"""
from pathlib import Path
import pandas as pd
from chart_style import *
from db import query
ROOT = Path(__file__).resolve().parents[1]; QR, IMG, PRO = ROOT / "analysis/query_results", ROOT / "analysis/charts", ROOT / "data/processed"; PRO.mkdir(exist_ok=True)
o = pd.read_csv(QR / "q06_who_gets_the_offers.csv"); fig, ax = figure("Most offers go to tutors who cannot teach at that hour", "January to September 2026, all offers sent to tutors", h=3.4, ncols=2); fig.subplots_adjust(left=.235, wspace=.12)
names = ["Calendar closed at that hour", "Open but already teaching", "Open and free"]; c = [GREY, GREY, BLUE]; hbar(ax[0], names, o.share_pct, [f"{v:.1f}%" for v in o.share_pct], c); ax[0].set_xlim(0, 100); ax[0].set_title("Share of offers", loc="left", fontsize=12, fontweight="bold"); hbar(ax[1], [""] * 3, o.accepted_pct, [f"{v:.1f}%" for v in o.accepted_pct], c); ax[1].set_xlim(0, 100); ax[1].set_title("Accepted", loc="left", fontsize=12, fontweight="bold"); save(fig, IMG / "who_gets_the_offers.png")
r = pd.read_csv(QR / "py02_rule_options.csv"); fig, ax = figure("Fixing the rule beats hiring", "Fill rate when 2026 requests are replayed under each option (simulation)", h=3.6); fig.subplots_adjust(left=.40, right=.94)
hbar(ax, [f"{a.option}. {a.rule}" for a in r.itertuples()], r.filled_pct, [f"{v:.1f}%" for v in r.filled_pct], [GREY, GREY, BLUE, BLUE, BLUE]); ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 20), [f"{x}%" for x in range(0, 101, 20)]); save(fig, IMG / "rule_options.png")
for name in ("requests", "tutors"):
    t = query(f"SELECT * FROM mart.{name} ORDER BY 1")
    for col in t.columns:
        if t[col].notna().any() and t[col].dropna().isin(["t", "f"]).all(): t[col] = t[col].map({"t": 1, "f": 0}).astype("Int64")
        if col.endswith("_at"): t[col] = t[col].str.replace(r"\+00$", "", regex=True)
    t.to_csv(PRO / f"{name}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); print(name, len(t))
