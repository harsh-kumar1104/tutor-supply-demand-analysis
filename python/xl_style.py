"""Shared styling for the Excel builder: one look, live formulas, clear input cells."""
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
INK, GRID = "1F2A37", "D5DAE1"
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
fill = lambda c: PatternFill("solid", fgColor=c)
box = Border(bottom=Side(style="thin", color=GRID)); INPUT = dict(font=F(color="0000FF"), fill=fill("FFFF99")); NOTE = F(color="666666", size=9); BOLD = F(bold=True)
def sheet(wb, name, title, sub, widths):
    ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False; ws["B2"] = title; ws["B2"].font = F(size=16, bold=True, color=INK); ws["B3"] = sub; ws["B3"].font = F(color="666666"); ws.column_dimensions["A"].width = 2
    for i, w in enumerate(widths): ws.column_dimensions[CL(i + 2)].width = w
    return ws
def head(ws, r, labels, c0=2, left=()):
    for i, t in enumerate(labels):
        c = ws.cell(r, c0 + i, t); c.font = F(bold=True, color="FFFFFF"); c.fill = fill(INK); c.alignment = Alignment(horizontal="left" if i == 0 or t in left else "right", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 30
def put(ws, ref, v, fmt=None, font=None, fill=None, align=None):
    c = ws[ref]; c.value = v; c.font = font or F(); c.border = box
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if align: c.alignment = Alignment(horizontal=align, wrap_text=align == "wrap", vertical="center") if align != "wrap" else Alignment(wrap_text=True, vertical="top")
    return c
def rows(ws, r0, data, fmts, left=(0,), c0=2):
    for i, row in enumerate(data):
        for j, v in enumerate(row): put(ws, f"{CL(c0 + j)}{r0 + i}", v, fmts[j], align="left" if j in left else "right")
    return r0 + len(data) - 1
def dropdown(ws, ref, formula): dv = DataValidation(type="list", formula1=formula, allow_blank=False, showErrorMessage=True, error="Choose a value from the list"); ws.add_data_validation(dv); dv.add(ref)
def table_sheet(wb, name, df, widths, tname):
    ws = wb.create_sheet(name)
    for j, c in enumerate(df.columns): ws.cell(1, j + 1, c).font = F(bold=True, color="FFFFFF"); ws.column_dimensions[CL(j + 1)].width = widths[j] if j < len(widths) else 12
    for i, row in enumerate(df.itertuples(index=False)):
        for j, v in enumerate(row): ws.cell(i + 2, j + 1, v.item() if hasattr(v, "item") else v)
    t = Table(displayName=tname, ref=f"A1:{CL(len(df.columns))}{len(df) + 1}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=False); ws.add_table(t); ws.freeze_panes = "A2"
    return {c: f"{name}!${CL(i + 1)}$2:${CL(i + 1)}${len(df) + 1}" for i, c in enumerate(df.columns)}
def readme(ws, title, sub, items):
    ws.title = "Read Me"; ws.sheet_view.showGridLines = False; ws.column_dimensions["A"].width = 2; ws.column_dimensions["B"].width = 26; ws.column_dimensions["C"].width = 100
    ws["B2"] = title; ws["B2"].font = F(size=18, bold=True, color=INK); ws["B3"] = sub; ws["B3"].font = F(color="666666")
    items = items + [("", ""), ("Yellow cell, blue text", "An input. Change it and the workbook recalculates."), ("Black text", "A formula or a label."), ("Blue text, no fill", "A figure observed in the data."), ("Disclosure", "All data is synthetic. No figure comes from any company or employer.")]
    for i, (a, b) in enumerate(items): ws[f"B{5 + i}"] = a; ws[f"B{5 + i}"].font = F(bold=True, color="0000FF" if a.startswith(("Yellow", "Blue")) else None); ws[f"C{5 + i}"] = b; ws[f"C{5 + i}"].font = F(); ws[f"C{5 + i}"].alignment = Alignment(wrap_text=True, vertical="top")
    for i, (a, b) in enumerate(items):
        if a.startswith("Yellow"): ws[f"B{5 + i}"].fill = fill("FFFF99")
def finish(wb):
    for w in wb.worksheets: w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
def chart_fix(ch):
    ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    if ch.title: ch.title.overlay = False
    if ch.legend: ch.legend.overlay = False; ch.legend.position = "b"
