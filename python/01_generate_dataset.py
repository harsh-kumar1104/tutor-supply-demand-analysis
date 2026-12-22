"""
01_generate_dataset.py
Synthetic data for the tutor supply and matching case study. No real company, tutor or student data is used.

The matching rule is simulated: each trial request is offered to five tutors at a time, ranked by popularity.
The rule does not look at tutor calendars. Fill rates, waiting times and offer fatigue all come out of that rule.

Run:  python python/01_generate_dataset.py
"""
import bisect, math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
from gen_util import Exporter
rng = np.random.default_rng(20260930); ROOT = Path(__file__).resolve().parents[1]; X = Exporter(ROOT, rng); UTC = timezone.utc
START, END = date(2026, 1, 1), date(2026, 9, 30)
SUBJECT = {"Math": .215, "Physics": .075, "Chemistry": .065, "Biology": .040, "Computer Science": .105, "Python": .055, "SAT": .080, "AP Calculus": .045, "English": .085, "Spanish": .085, "French": .035, "Guitar": .050, "Piano": .045, "Singing": .020}
STUDENT = {"United States": (.56, [("America/New_York", .49), ("America/Chicago", .28), ("America/Denver", .06), ("America/Los_Angeles", .17)]), "Canada": (.11, [("America/Toronto", .65), ("America/Vancouver", .35)]), "United Kingdom": (.11, [("Europe/London", 1)]),
           "Australia": (.08, [("Australia/Sydney", 1)]), "India": (.06, [("Asia/Kolkata", 1)]), "United Arab Emirates": (.05, [("Asia/Dubai", 1)]), "Singapore": (.03, [("Asia/Singapore", 1)])}
TUTOR_TZ = {"India": "Asia/Kolkata", "United States": "America/New_York", "Canada": "America/Toronto", "United Kingdom": "Europe/London", "Philippines": "Asia/Manila", "South Africa": "Africa/Johannesburg", "Spain": "Europe/Madrid", "Mexico": "America/Mexico_City"}
BASE_C = {"India": .46, "United States": .20, "Canada": .07, "United Kingdom": .08, "Philippines": .06, "South Africa": .05, "Spain": .03, "Mexico": .05}
STEM = {"Math", "Physics", "Chemistry", "Biology", "Computer Science", "Python", "AP Calculus"}
SEASON = {1: 1.06, 2: 1.00, 3: .98, 4: 1.05, 5: 1.00, 6: .84, 7: .86, 8: 1.08, 9: 1.22}
pick = lambda d: list(d)[int(rng.choice(len(d), p=np.array(list(d.values()), float) / sum(d.values())))]
iso = lambda t: datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d %H:%M:%S") if t else ""
Z = {k: ZoneInfo(k) for k in set(TUTOR_TZ.values()) | {z for _, v in STUDENT.values() for z, _ in v}}
_off = {}
def local(ts, tz):
    k = (tz, int(ts // 86400))
    if k not in _off: _off[k] = datetime.fromtimestamp(k[1] * 86400 + 43200, Z[tz]).utcoffset().total_seconds()
    t = ts + _off[k]; return int((t // 86400 + 3) % 7), int(t % 86400 // 3600)                 # Monday = 0, hour

# ---------------------------------------------------------------- tutors and weekly calendars
tutors = []
for i in range(1420):
    s = pick({k: v ** .85 for k, v in SUBJECT.items()}); w = dict(BASE_C)
    if s in STEM: w["India"] *= 1.45; w["Spain"] *= .3; w["Mexico"] *= .5
    if s in ("Spanish",): w.update({"India": .06, "Mexico": .34, "Spain": .26})
    if s in ("English",): w["Philippines"] *= 3.0
    c = pick(w); sup = bool(rng.random() < .21); join = START - timedelta(days=int(rng.exponential(420))) if rng.random() < .86 else START + timedelta(days=int(rng.integers(0, 260)))
    left = join + timedelta(days=int(rng.exponential(900)) + 60); left = left if START <= left <= END else (None if left > END else None)
    days = sorted(rng.choice(7, size=int(rng.choice([3, 4, 5, 6, 7], p=[.10, .20, .32, .24, .14])), replace=False)); u, grid = rng.random(), {}
    if c in ("India",): pat = [(17, 22, .52), (5, 9, .26), (0, 5, .08), (10, 15, .14)]
    elif c == "Philippines": pat = [(18, 23, .50), (6, 10, .28), (20, 24, .22)]
    elif c in ("United States", "Canada", "Mexico"): pat = [(16, 21, .60), (9, 14, .28), (18, 22, .12)]
    else: pat = [(16, 21, .62), (9, 14, .30), (21, 24, .08)]
    for d in days:
        a, b, _ = pat[int(rng.choice(len(pat), p=np.array([p[2] for p in pat]) / sum(p[2] for p in pat)))] if rng.random() < .25 or not grid else last
        last = (a, b, 0); s0 = a + int(rng.integers(0, 2)); n = max(3, min(b - s0 + 2, int(rng.integers(3, 8)))); grid[int(d)] = (s0, min(24, s0 + n))
    upd = max(join, END - timedelta(days=int(rng.exponential(150)))) if rng.random() < .9 else join
    tutors.append(dict(id=f"T{i+1:05d}", subject=s, country=c, tz=TUTOR_TZ[c], sup=sup, join=join, left=left, grid=grid, upd=upd, pop=float(rng.lognormal(.5 if sup else 0, .85)), offers=[], busy={}, stale=(END - upd).days > 120,
                       rating=round(float(np.clip(rng.normal(4.88 if sup else 4.63, .05 if sup else .18), 3.5, 5)), 2), rate=round(float(rng.normal(33, 6)))))
by_subject = {s: [t for t in tutors if t["subject"] == s] for s in SUBJECT}
open_at = lambda t, ts: (lambda dh: dh[0] in t["grid"] and t["grid"][dh[0]][0] <= dh[1] < t["grid"][dh[0]][1])(local(ts, t["tz"]))
ts0, ts1 = datetime(2026, 1, 1, tzinfo=UTC).timestamp(), datetime(2026, 10, 1, tzinfo=UTC).timestamp()

# ---------------------------------------------------------------- regular weekly lessons (these use up tutor hours)
lessons = []
for k in range(23500):
    s = pick(SUBJECT); c = pick({a: b[0] for a, b in STUDENT.items()}); stz = pick(dict(STUDENT[c][1])); pool = by_subject[s]; w = np.array([t["pop"] ** 1.35 for t in pool]); start = START + timedelta(days=int(rng.integers(-90, 270))); weeks = int(min(rng.geometric(.075), 40)); t = None
    for _ in range(12):
        t = pool[int(rng.choice(len(pool), p=w / w.sum()))]; d = int(rng.choice(list(t["grid"]))); h = int(rng.integers(t["grid"][d][0], t["grid"][d][1])); dd = start + timedelta(days=(d - start.weekday()) % 7)
        ts = datetime(dd.year, dd.month, dd.day, h, tzinfo=Z[t["tz"]]).timestamp(); lh = local(ts, stz)[1]
        if 8 <= lh <= 21 and (d, h) not in t["busy"]: break
    else: continue
    sid = f"S{k+1:05d}"
    for wk in range(weeks):
        x = dd + timedelta(days=7 * wk); ts = datetime(x.year, x.month, x.day, h, tzinfo=Z[t["tz"]]).timestamp()
        if not (START <= x <= END) or x < t["join"] or (t["left"] and x > t["left"]): continue
        r = rng.random(); st = "Completed" if r < .872 else "Cancelled by Student" if r < .938 else "Student No Show" if r < .966 else "Cancelled by Tutor" if r < .989 else "Tutor No Show"
        lessons.append([ts, t["id"], sid, s, st, int(rng.choice([55, 55, 55, 55, 85]))]); t["busy"].setdefault((d, h), set()).add(x.isocalendar()[:2])

# ---------------------------------------------------------------- trial requests and the offer rule
LOCAL_P = np.array([.4,.5,.6,.7,.7,.8,1.6,3.0,4.0,4.4,3.6,2.0,.7]); LOCAL_P /= LOCAL_P.sum()     # 09:00 to 21:00
reqs, offers = [], []; d = START; m0 = 0
while d <= END:
    g = (1.028 ** ((d - START).days / 30.4)) * SEASON[d.month] * [1.08, 1.1, 1.06, 1.02, .88, .86, 1.0][d.weekday()]
    for _ in range(rng.poisson(62 * g)):
        c = pick({a: b[0] for a, b in STUDENT.items()}); z = pick(dict(STUDENT[c][1])); s = pick(SUBJECT); ts = datetime(d.year, d.month, d.day, int(rng.choice(np.arange(8, 23))), int(rng.integers(60)), tzinfo=Z[z]).timestamp()
        for _ in range(9):
            sd = datetime.fromtimestamp(ts, Z[z]).date() + timedelta(days=int(rng.choice([1, 2, 3, 4, 5], p=[.30, .30, .20, .12, .08]))); h = int(rng.choice(np.arange(9, 22), p=LOCAL_P)) if sd.weekday() < 5 else int(rng.integers(9, 20)); slot = datetime(sd.year, sd.month, sd.day, h, tzinfo=Z[z]).timestamp()
            if slot - ts > 14 * 3600: break
        reqs.append(dict(ts=ts, slot=slot, country=c, tz=z, subject=s))
    d += timedelta(days=1)
reqs = sorted([r for r in reqs if ts0 <= r["ts"] < ts1], key=lambda r: r["ts"])
def respond(t, r, sent):
    day = datetime.fromtimestamp(r["slot"], Z[t["tz"]]).date(); dh = local(r["slot"], t["tz"]); is_open = open_at(t, r["slot"]); busy = day.isocalendar()[:2] in t["busy"].get(dh, ())
    lo = bisect.bisect_left(t["offers"], sent - 7 * 86400); load = len(t["offers"]) - lo; hr = local(sent, t["tz"])[1]; asleep = hr < 7; fatigue = math.exp(-load / 14)
    free = is_open and not busy and not (t["stale"] and rng.random() < .30)
    p = (.80 if free else .075) * (.35 + .65 * fatigue) * (.45 if asleep else 1)
    u = rng.random(); delay = float(np.clip(rng.lognormal(math.log(24), .95), 1, 118)) * 60
    if u < p: return "Accepted", sent + delay
    return ("Declined", sent + delay) if rng.random() < (.42 if not asleep else .10) * (.45 + .55 * fatigue) else ("Missed", None)
for i, r in enumerate(reqs):
    r["id"] = f"TR{i+1:06d}"; day = datetime.fromtimestamp(r["ts"], UTC).date(); pool = [t for t in by_subject[r["subject"]] if t["join"] <= day and not (t["left"] and t["left"] < day)]
    score = np.array([math.log(t["pop"]) + (.35 if t["sup"] else 0) + (.45 if (day - t["join"]).days < 45 else 0) for t in pool]) + rng.normal(0, .75, len(pool)); order = np.argsort(-score)[:20]; r.update(outcome=None, allot=None, tutor=None, waves=0)
    for wv in range(4):
        sent = r["ts"] + 120 + wv * 7200; got = []; r["waves"] = wv + 1
        if sent > r["slot"] - 3 * 3600: break
        for j in order[wv * 5:wv * 5 + 5]:
            t = pool[j]; st, at = respond(t, r, sent); t["offers"].append(sent); o = [r["id"], t["id"], wv + 1, sent, at, st]; offers.append(o)
            if st == "Accepted": got.append((at, o, t))
        if got:
            at, o, t = min(got, key=lambda x: x[0]); o[5] = "Allotted"; r.update(outcome="Filled at requested time", allot=at, tutor=t["id"]); break
    if not r["outcome"]:
        if rng.random() < .80: r["outcome"] = "Moved to another time"; r["allot"] = r["ts"] + (8 + float(rng.lognormal(math.log(11), .6))) * 3600; r["tutor"] = pool[int(rng.choice(order))]["id"] if len(order) else None
        else: r["outcome"] = "Lost, no tutor found"
    p_done = {"Filled at requested time": .775, "Moved to another time": .635}.get(r["outcome"], 0); r["done"] = bool(rng.random() < p_done); r["paid"] = bool(r["done"] and rng.random() < .305); r["usd"] = round(float(np.clip(rng.lognormal(5.45, .58), 60, 1800)), 2) if r["paid"] else 0

# ---------------------------------------------------------------- messy exports
SV = {"Math": ["Maths", "math "], "Computer Science": ["CS", "Comp Sci"], "AP Calculus": ["AP Calc"], "SAT": ["SAT Prep"], "Physics": ["physics"], "English": ["ESL"], "Spanish": ["spanish "]}; CV = {"United States": ["USA", "US"], "United Kingdom": ["UK", "GB"], "United Arab Emirates": ["UAE"]}
OV = {"Missed": ["missed", "No response", "EXPIRED"], "Declined": ["declined", "Rejected"], "Accepted": ["accepted"], "Allotted": ["allotted", "ALLOTTED"]}; LV = {"Completed": ["completed", "Done"], "Student No Show": ["SNS"], "Tutor No Show": ["TNS"], "Cancelled by Student": ["Canceled by student"]}
DN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]; DL = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
def ampm(h): h %= 24; return f"{(h - 1) % 12 + 1}:00 {'AM' if h < 12 else 'PM'}"
rows = [[t["id"], t["subject"], X.variant(t["country"], {"United States": ["USA"], "United Kingdom": ["UK"]}, .1), t["tz"], "Y" if t["sup"] else "N", t["rating"], t["rate"], t["join"], t["left"] or ""] for t in tutors]
X.duplicate(rows, .012, "tutors: exact duplicate rows"); X.write("tutors_raw", ["tutor_id", "subject", "tutor_country", "timezone", "is_supertutor", "avg_rating", "hourly_rate_usd", "joined_date", "left_date"], rows)
rows = []
for t in tutors:
    for dd, (a, b) in t["grid"].items():
        e = b
        if X.chance(.006, "availability: end time earlier than start (typed the wrong way round)"): a, e = b % 24, a
        f12 = X.chance(.14, "availability: 12-hour clock format"); rows.append([t["id"], DL[dd] if rng.random() < .2 else DN[dd], ampm(a) if f12 else f"{a % 24:02d}:00", ampm(e) if f12 else f"{e % 24:02d}:00", t["upd"]])
X.duplicate(rows, .008, "availability: exact duplicate rows"); X.write("tutor_availability_raw", ["tutor_id", "weekday", "start_local", "end_local", "last_updated"], rows)
rows = []
for r in reqs:
    tz = r["tz"]
    if X.chance(.011, "requests: missing student time zone"): tz = ""
    rows.append([r["id"], iso(r["ts"]), X.variant(r["subject"], SV, .11), X.variant(r["country"], CV, .12), tz, iso(r["slot"]), r["waves"], r["outcome"], iso(r["allot"]), r["tutor"] or "", int(r["done"]), int(r["paid"]), f'{r["usd"]:.2f}' if r["paid"] else ""])
X.duplicate(rows, .009, "requests: exact duplicate rows"); X.write("trial_requests_raw", ["request_id", "requested_at_utc", "subject", "country", "student_timezone", "preferred_start_utc", "offer_waves", "outcome", "allotted_at_utc", "allotted_tutor_id", "trial_completed", "became_customer", "first_package_usd"], rows, gz=True)
rows = []
for k, o in enumerate(offers):
    sent, at = o[3], o[4]
    if at and X.chance(.004, "offers: response stamped before the offer (phone clock)"): at = sent - float(rng.uniform(60, 900))
    rows.append([f"OF{k+1:07d}", o[0], o[1], o[2], iso(sent), iso(at), X.variant(o[5], OV, .09)])
X.duplicate(rows, .006, "offers: exact duplicate rows"); X.write("tutor_offers_raw", ["offer_id", "request_id", "tutor_id", "wave", "sent_at_utc", "responded_at_utc", "response"], rows, gz=True)
lessons.sort(key=lambda l: l[0]); rows = []
for k, l in enumerate(lessons):
    dur = l[5]
    if X.chance(.0025, "lessons: duration over 5 hours (room left open)"): dur = int(rng.integers(320, 900))
    rows.append([f"LS{k+1:07d}", l[1], l[2], X.variant(l[3], SV, .08), iso(l[0]), dur, X.variant(l[4], LV, .1)])
X.duplicate(rows, .005, "lessons: exact duplicate rows"); X.write("lessons_raw", ["lesson_id", "tutor_id", "student_id", "subject", "start_utc", "duration_min", "status"], rows, gz=True); X.save_defects()
if __name__ == "__main__":
    import collections
    n = len(reqs); c = collections.Counter(r["outcome"] for r in reqs); print({k: round(v / n, 3) for k, v in c.items()}, "offers/request", round(len(offers) / n, 1), collections.Counter(o[5] for o in offers))
    for q in range(1, 10): z = [r for r in reqs if datetime.fromtimestamp(r["ts"], UTC).month == q]; print(q, len(z), round(sum(r["outcome"][0] == "F" for r in z) / len(z), 3), end=" | ")
    print(); [print(s, round(np.mean([r["outcome"][0] == "F" for r in reqs if r["subject"] == s]), 2), len(by_subject[s]), end=" | ") for s in SUBJECT]
