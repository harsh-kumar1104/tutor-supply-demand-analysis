"""
06_build_excel.py
Builds excel/tutor_supply_model.xlsx: explorer, cover heatmaps, hiring planner, rule options and impact model, all with live formulas.
Run:  python python/06_build_excel.py
"""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, DataBarRule
from db import query
from xl_style import *
ROOT = Path(__file__).resolve().parents[1]; QR = ROOT / "analysis/query_results"; wb = Workbook()
readme(wb.active, "Tutor supply model", "Companion workbook to the tutor supply and matching case study.", [("Fill Explorer", "Monthly fill rate for any subject and region. SUMIFS over the Data sheet with dropdowns."), ("Cover Heatmap", "Open tutors and fill rate by hour, in the parent's local time."), ("Hiring Planner", "How many tutors each subject, region and time block needs to reach a target you set."), ("Rule Options", "Five matching rules replayed on the recorded requests."), ("Impact Model", "Value, cost and payback for the option you choose."), ("Data", "Month x subject x region x time block. An Excel table, ready for a PivotTable.")])
data = query("SELECT to_char(month, 'YYYY-MM') AS month, subject, region, time_block, count(*) AS requests, sum(filled::int) AS filled, sum((outcome = 'Moved to another time')::int) AS moved, sum((outcome LIKE 'Lost%')::int) AS lost, sum(offers) AS offers, sum(offers_open) AS offers_open, sum(open_tutors) AS open_tutor_sum FROM mart.requests GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 3, 4")
months = sorted(data.month.unique()); ws = sheet(wb, "Fill Explorer", "Fill explorer", "Pick a subject and region in the yellow cells. Everything on this sheet recalculates.", [34] + [10] * 9 + [12])
D = table_sheet(wb, "Data", data, [10, 18, 22, 22], "FillData"); lst = wb.create_sheet("Lists")
for j, v in enumerate([["All"] + sorted(data.subject.unique()), ["All"] + sorted(data.region.unique()), ["B", "C", "D", "E"]]):
    for i, x in enumerate(v): lst.cell(i + 1, j + 1, x)
for r, lab, col, n in ((5, "Subject", "A", data.subject.nunique() + 1), (6, "Region", "B", data.region.nunique() + 1)): put(ws, f"B{r}", lab, font=BOLD); ws.merge_cells(f"C{r}:E{r}"); put(ws, f"C{r}", "All", **INPUT); dropdown(ws, f"C{r}", f"=Lists!${col}$1:${col}${n}")
head(ws, 8, ["Measure"] + months + ["Jan to Sep"]); crit = f'{D["subject"]},IF($C$5="All","*",$C$5),{D["region"]},IF($C$6="All","*",$C$6)'
for i, (lab, k) in enumerate([("Trial requests", "requests"), ("Filled at requested time", "filled"), ("Moved to another time", "moved"), ("Lost", "lost"), ("Offers sent", "offers"), ("Offers to open tutors", "offers_open"), ("Open tutors (sum over requests)", "open_tutor_sum")]):
    r = 9 + i; put(ws, f"B{r}", lab)
    for j in range(9): put(ws, f"{CL(3 + j)}{r}", f'=SUMIFS({D[k]},{D["month"]},{CL(3 + j)}$8,{crit})', "#,##0")
    put(ws, f"L{r}", f"=SUM(C{r}:K{r})", "#,##0", BOLD)
for i, (lab, a, b, f) in enumerate([("Fill rate", 10, 9, "0.0%"), ("Lost rate", 12, 9, "0.0%"), ("Offers per request", 13, 9, "0.0"), ("Offers that reach an open tutor", 14, 13, "0.0%"), ("Open tutors per request", 15, 9, "0.0")]):
    r = 17 + i; put(ws, f"B{r}", lab, font=BOLD)
    for j in range(10): c = CL(3 + j); put(ws, f"{c}{r}", f"=IF({c}{b}=0,0,{c}{a}/{c}{b})", f)
ws.conditional_formatting.add("C17:K17", ColorScaleRule(start_type="min", start_color="F8C9C9", end_type="max", end_color="9DC8F7")); ws.freeze_panes = "C9"
h = pd.read_csv(QR / "q16_open_tutors_by_hour.csv"); h = h[h.hour.between(9, 21)]; regs = sorted(h.region.unique()); ws = sheet(wb, "Cover Heatmap", "Cover by hour", "Hour is the parent's local time. Open tutors means right subject, calendar open, no lesson at that hour.", [26] + [7] * 13)
for k, (t, col, f) in enumerate([("Open tutors per request", "open_tutors", "0.0"), ("Filled at requested time", "filled_pct", "0%"), ("Requests", "requests", "#,##0")]):
    r0 = 5 + k * 6; head(ws, r0, [t] + [f"{x:02d}:00" for x in range(9, 22)])
    for i, g in enumerate(regs):
        put(ws, f"B{r0 + 1 + i}", g)
        for j, x in enumerate(range(9, 22)): v = h[(h.region == g) & (h.hour == x)][col]; put(ws, f"{CL(3 + j)}{r0 + 1 + i}", (float(v.iloc[0]) / (100 if f == "0%" else 1)) if len(v) else None, f)
    ws.conditional_formatting.add(f"C{r0 + 1}:O{r0 + 3}", ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color="6AABF1"))
c = pd.read_csv(QR / "q19_cover_by_cell.csv"); ws = sheet(wb, "Hiring Planner", "Hiring planner", "Tutors needed so that every cell reaches the target. Most cells need none.", [20, 24, 22, 11, 13, 11, 12, 14])
put(ws, "B5", "Target open tutors per request", font=BOLD); put(ws, "D5", 5, "0", **INPUT); put(ws, "B6", "Ignore cells with fewer requests than", font=BOLD); put(ws, "D6", 40, "0", **INPUT); n = len(c)
put(ws, "F5", "Tutors to hire", font=NOTE); put(ws, "G5", f"=SUM(H10:H{9 + n})", "#,##0", BOLD); put(ws, "F6", "Cells below target", font=NOTE); put(ws, "G6", f'=COUNTIF(H10:H{9 + n},">0")', "#,##0", BOLD)
head(ws, 9, ["Subject", "Region", "Time block", "Requests", "Open tutors", "Fill rate", "Tutors needed", "Status"], left=("Region", "Time block", "Status"))
rows(ws, 10, [[a.subject, a.region, a.time_block, a.requests, a.open_tutors, f"={a.filled}/E{10 + i}", f"=IF(E{10 + i}<$D$6,0,ROUNDUP(MAX(0,$D$5-F{10 + i}),0))", f'=IF(E{10 + i}<$D$6,"Too few requests",IF(H{10 + i}>0,"Hire","Covered"))'] for i, a in enumerate(c.itertuples())], [None, None, None, "#,##0", "0.0", "0%", "0", None], left=(0, 1, 2, 7))
ws.conditional_formatting.add(f"I10:I{9 + n}", CellIsRule(operator="equal", formula=['"Hire"'], font=Font(color="B42318", bold=True), fill=PatternFill("solid", bgColor="FDECEC"))); ws.freeze_panes = "B10"; ws.auto_filter.ref = f"B9:I{9 + n}"
o = pd.read_csv(QR / "py02_rule_options.csv"); ws = sheet(wb, "Rule Options", "Matching rules replayed on 2026 requests", "Output of python/04_rule_simulation.py. Option A is the current rule.", [9, 56, 12, 12, 16, 16]); head(ws, 5, ["Option", "Rule", "New tutors", "Fill rate", "Offers per request", "Change in fill (pp)"], left=("Rule",))
rows(ws, 6, [[a.option, a.rule, a.new_tutors, a.filled_pct / 100, a.offers_per_request, f"=(E{6 + i}-$E$6)*100"] for i, a in enumerate(o.itertuples())], [None, None, "0", "0.0%", "0.0", "+0.0;-0.0;0.0"], left=(0, 1)); ws.conditional_formatting.add("E6:E10", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color="9DC8F7"))
b = pd.read_csv(QR / "q18_impact_baseline.csv").iloc[0]; ws = sheet(wb, "Impact Model", "Impact model", "Projection, not a result. Yellow cells are assumptions you can change.", [50, 16, 60]); BL = F(color="0000FF")
head(ws, 5, ["Choice", "Value", "Source or reasoning"], left=("Source or reasoning",)); put(ws, "B6", "Option to evaluate"); put(ws, "C6", "C", **INPUT); dropdown(ws, "C6", "=Lists!$C$1:$C$4"); put(ws, "D6", '=INDEX(\'Rule Options\'!C6:C10,MATCH(C6,\'Rule Options\'!B6:B10,0))', font=NOTE); put(ws, "B7", "Share of the simulated gain we expect"); put(ws, "C7", .6, "0%", **INPUT); put(ws, "D7", "Real tutors may answer less reliably than the acceptance table suggests", font=NOTE)
L = [("Requests per year", int(b.requests_per_year), "#,##0", "Query q18, nine months annualised", BL), ("Missed requests per year", f"=C10*(1-{b.filled_pct / 100})", "#,##0", "Observed fill rate, query q18", None), ("Share of misses that are moved, not lost", b.moved / (b.moved + b.lost), "0.0%", "Query q18", BL), ("Customer rate, filled at requested time", b.customer_rate_filled, "0.0%", "Query q18", BL), ("Customer rate, moved to another time", b.customer_rate_moved, "0.0%", "Query q18", BL), ("First-package value per customer (USD)", b.usd_per_customer, "$#,##0.00", "Query q18", BL),
     ("Platform share after tutor pay", .35, "0%", "ASSUMPTION", 1), ("Minutes an advisor spends re-arranging a missed request", 25, "0", "ASSUMPTION", 1), ("Advisor cost per hour (USD)", 2.6, "$0.00", "ASSUMPTION, about INR 225", 1), ("One-off product build (USD)", 6000, "$#,##0", "ASSUMPTION: calendar check, offer queue, testing. Zero for option B", 1), ("Cost to recruit and onboard one tutor (USD)", 90, "$#,##0", "ASSUMPTION, used for option B", 1)]
head(ws, 9, ["Inputs", "Value", "Source or reasoning"], left=("Source or reasoning",))
for i, (a, v, f, nt, st) in enumerate(L):
    r = 10 + i; put(ws, f"B{r}", a); put(ws, f"C{r}", v, f, **(INPUT if st == 1 else dict(font=st or F()))); put(ws, f"D{r}", nt, font=NOTE)
ws["C17"].comment = None; head(ws, 22, ["Result per year", "Value", "How it is calculated"], left=("How it is calculated",))
M = [("Extra requests filled at the requested time", "=C10*(INDEX('Rule Options'!E6:E10,MATCH(C6,'Rule Options'!B6:B10,0))-'Rule Options'!E6)*C7", "#,##0", "Requests x simulated gain x share expected"), ("Extra customers from moved requests", "=C23*C12*(C13-C14)", "#,##0", "They convert better at the time they asked for"), ("Extra customers from lost requests", "=C23*(1-C12)*C13", "#,##0", "They would otherwise be zero"), ("Extra customers", "=C24+C25", "#,##0", ""), ("Extra first-package value (USD)", "=C26*C15", "$#,##0", ""), ("Extra contribution (USD)", "=C27*C16", "$#,##0", "After tutor pay"), ("Advisor time saved (USD)", "=C23*C17/60*C18", "$#,##0", "No re-arranging"), ("Cost in year 1 (USD)", "=IF(C6=\"B\",'Rule Options'!D7*C20,C19)", "$#,##0", "Build, or recruiting for option B"), ("Net gain, year 1 (USD)", "=C28+C29-C30", "$#,##0;-$#,##0", ""), ("Payback (months)", '=IF(C28+C29<=0,"None",C30/((C28+C29)/12))', "0.0", "")]
for i, (a, v, f, nt) in enumerate(M): r = 23 + i; put(ws, f"B{r}", a, font=BOLD if a.startswith("Net") else None); put(ws, f"C{r}", v, f, font=BOLD if a.startswith("Net") else None); put(ws, f"D{r}", nt, font=NOTE)
wb._sheets = [wb[x] for x in ["Read Me", "Fill Explorer", "Cover Heatmap", "Hiring Planner", "Rule Options", "Impact Model", "Data", "Lists"]]; wb["Lists"].sheet_state = "hidden"; finish(wb); wb.save(ROOT / "excel/tutor_supply_model.xlsx"); print("saved excel/tutor_supply_model.xlsx")
