"""
04_rule_simulation.py
Replays all 2026 trial requests under different matching rules before anyone changes the product.
  Requests, calendars and lessons     as recorded
  Chance that a tutor says yes        from the observed acceptance table (q11): open or not, recent offer load, local night
  Priority of each tutor              from how often the current rule picked them when they were eligible
Option A repeats the current rule. It must land close to the recorded fill rate, otherwise the other options mean nothing.
Run:  python python/04_rule_simulation.py
"""
from collections import defaultdict, deque
from pathlib import Path
import numpy as np, pandas as pd
from db import query
OUT = Path(__file__).resolve().parents[1] / "analysis" / "query_results"; REPS = 4
req = query("SELECT request_id, subject, extract(epoch FROM requested_at) AS ts, extract(epoch FROM slot_at) AS slot, filled::int AS filled, offers FROM mart.requests ORDER BY requested_at")
tut = query("SELECT tutor_id, subject, timezone, extract(epoch FROM joined_date) AS j, extract(epoch FROM coalesce(left_date, date '2030-01-01')) AS l FROM core.tutors")
opn = query("""SELECT r.request_id, h.tutor_id FROM core.requests r JOIN core.tutors t ON t.subject = r.subject JOIN core.tutor_hours h ON h.tutor_id = t.tutor_id AND h.isodow = extract(isodow FROM r.slot_at AT TIME ZONE t.timezone)
  AND h.hour_local = extract(hour FROM r.slot_at AT TIME ZONE t.timezone) WHERE NOT EXISTS (SELECT 1 FROM core.lessons l WHERE l.tutor_id = t.tutor_id AND l.start_at = r.slot_at)""")
acc = query("SELECT * FROM (SELECT (calendar_open AND NOT has_lesson)::int AS open, least(offers_prev_7d / 3, 9) AS band, (sent_hour_local < 7)::int AS night, avg((response IN ('Accepted', 'Allotted'))::int) AS p FROM mart.offers GROUP BY 1, 2, 3) x")
fresh = query("SELECT avg((response IN ('Accepted', 'Allotted'))::int) FILTER (WHERE calendar_age_days <= 120) / avg((response IN ('Accepted', 'Allotted'))::int) AS k FROM mart.offers WHERE calendar_open AND NOT has_lesson").k[0]
seen = query("SELECT tutor_id, count(*) AS n FROM core.offers GROUP BY 1").set_index("tutor_id").n
offset = {z: pd.Timestamp("2026-07-01", tz=z).utcoffset().total_seconds() for z in tut.timezone.unique()}
P = defaultdict(lambda: .03, {(int(a.open), int(a.band), int(a.night)): float(a.p) for a in acc.itertuples()})
open_map = opn.groupby("request_id").tutor_id.apply(set).to_dict(); days = {}
rq = [(a.request_id, a.subject, a.ts, a.slot) for a in req.itertuples()]
tut["elig"] = [sum(1 for r in req[req.subject == s].ts.to_numpy()[::25] if j <= r <= l) * 25 + 25 for s, j, l in zip(tut.subject, tut.j, tut.l)]; tut["w"] = tut.tutor_id.map(seen).fillna(.5) / tut.elig

def run(only_open=False, rotate=False, boost=1.0, hires=0, seed=0, spread=1.0):
    rng = np.random.default_rng(seed); T = tut
    clone = {}
    if hires:                                                       # new tutors copy the calendar of an existing tutor, spread by demand
        share = req.subject.value_counts(normalize=True); extra = []
        for k in range(hires):
            s = rng.choice(share.index, p=share.values); src = tut[(tut.subject == s) & (tut.l > 1.8e9)].sample(1, random_state=int(rng.integers(1e9))).iloc[0].copy(); clone.setdefault(src.tutor_id, []).append(f"N{k}"); src["tutor_id"] = f"N{k}"; src["j"] = 0; src["w"] = T.w.median() * 1.6; extra.append(src)
        T = pd.concat([tut, pd.DataFrame(extra)])
    pools = {s: (g.tutor_id.to_numpy(), g.w.to_numpy(float), g.j.to_numpy(), g.l.to_numpy(), g.timezone.map(offset).to_numpy()) for s, g in T.groupby("subject")}; log = defaultdict(deque); filled = 0; sent_n = 0; wait = []
    for rid, s, ts, slot in rq:
        ids, w, j, l, off = pools[s]; ok = (j <= ts) & (l >= ts); om = open_map.get(rid, set()); isopen = np.fromiter((i in om for i in ids), bool, len(ids))
        if clone: isopen |= np.fromiter((any(i in clone.get(o, ()) for o in om) if i[0] == "N" else False for i in ids), bool, len(ids))
        cand = np.where(ok & isopen)[0] if only_open else np.where(ok)[0]
        if len(cand) == 0: continue
        key = spread * np.log(w[cand]) + rng.gumbel(0, .55, len(cand))
        if rotate:
            load = np.array([sum(1 for x in log[ids[c]] if x > ts - 604800) for c in cand]); key = key * .35 - .22 * load
        order = cand[np.argsort(-key)][:20]
        for wv in range(0, len(order), 5):
            sent = ts + 120 + wv / 5 * 7200
            if sent > slot - 10800: break
            hit = False
            for c in order[wv:wv + 5]:
                i = ids[c]; q = log[i]
                while q and q[0] < sent - 604800: q.popleft()
                night = int(((sent + off[c]) % 86400) < 25200); o = int(isopen[c]); p = P[(o, min(len(q) // 3, 9), night)] * (boost if o else 1); q.append(sent); sent_n += 1; hit |= rng.random() < min(p, .97)
            if hit: filled += 1; wait.append(wv / 5 * 2 + .3); break
    return filled / len(rq), sent_n / len(rq), float(np.mean(wait))

obs_fill, obs_off = req.filled.mean(), req.offers.mean(); rows = []
# How strongly the rule favours popular tutors is not recorded, so it is calibrated until option A matches the recorded results.
fit = {s: run(seed=99, spread=s) for s in (.2, .3, .4, .5, .6, .7, .8, 1.0)}; SPREAD = min(fit, key=lambda s: abs(fit[s][0] - obs_fill) + abs(fit[s][1] - obs_off) / 40)
for code, name, kw in [("A", "Current rule", {}), ("B", "Current rule plus 100 new tutors", dict(hires=100)), ("C", "Ask only tutors who are open at that hour", dict(only_open=True)), ("D", "C, and rotate offers to tutors asked less often", dict(only_open=True, rotate=True)), ("E", "D, and keep every calendar under 120 days old", dict(only_open=True, rotate=True, boost=float(fresh)))]:
    r = np.array([run(seed=s, spread=SPREAD, **kw) for s in range(REPS)]).mean(0); rows.append(dict(option=code, rule=name, new_tutors=kw.get("hires", 0), filled_pct=round(100 * r[0], 1), offers_per_request=round(r[1], 1)))
res = pd.DataFrame(rows); res["change_in_fill_pp"] = (res.filled_pct - res.filled_pct[0]).round(1); res.to_csv(OUT / "py02_rule_options.csv", index=False)
pd.DataFrame([dict(source="Recorded 2026", filled_pct=round(100 * obs_fill, 1), offers_per_request=round(obs_off, 1)), dict(source="Replay of the current rule", filled_pct=rows[0]["filled_pct"], offers_per_request=rows[0]["offers_per_request"])]).to_csv(OUT / "py03_simulation_fit.csv", index=False)
print("spread", SPREAD); print(f"recorded {100 * obs_fill:.1f}% filled, {obs_off:.1f} offers per request"); print(res.to_string(index=False))
