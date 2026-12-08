"""Builds model/AML_Credit_Model.xlsx with live Excel formulas (no hard-coded outputs)."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(HERE, "outputs", "model.json")))
A = m["assumptions"]

NAVY, BLUE, GREY = "002D72", "056DAE", "F2F4F7"
hdr = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor=NAVY)
inp = Font(color="0000FF"); bold = Font(bold=True)
thin = Border(bottom=Side(style="thin", color="BFC5CE"))

wb = Workbook()

def header(ws, row, labels):
    for i, l in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=l); c.font = hdr; c.fill = fill
        c.alignment = Alignment(horizontal="center")

# ---------------- Inputs ----------------
ws = wb.active; ws.title = "Inputs"
ws["A1"] = "Aston Martin Lagonda - credit model inputs (blue = assumption you can change)"; ws["A1"].font = Font(bold=True, size=12, color=NAVY)
rows = [
    ("GBP/USD", A["gbpusd"]), ("SONIA", A["sonia"]), ("SSTL margin", A["sstl_margin"]),
    ("Other interest (GBP m)", A["other_interest"]), ("Minimum liquidity test (GBP m)", A["min_liquidity_test"]),
    ("FY2026 guided net cash interest (GBP m)", 160.0),
    ("EV multiple at default (x)", A["recovery"]["ev_multiple"]), ("Share of value in drop-down IP subsidiary", A["recovery"]["ip_share"]),
    ("Administration cost (% of EV)", A["recovery"]["admin_cost"]),
]
for i, (k, v) in enumerate(rows, start=3):
    ws.cell(row=i, column=1, value=k); c = ws.cell(row=i, column=2, value=v); c.font = inp
ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 14
# named refs (cell addresses)
I = {"fx": "Inputs!$B$3", "sonia": "Inputs!$B$4", "margin": "Inputs!$B$5", "oth": "Inputs!$B$6",
     "minliq": "Inputs!$B$7", "int26": "Inputs!$B$8", "evx": "Inputs!$B$9", "ip": "Inputs!$B$10", "adm": "Inputs!$B$11"}

ws["A14"] = "Scenario inputs"; ws["A14"].font = bold
header(ws, 15, ["Item", "Base 2027", "Base 2028", "Downside 2027", "Downside 2028"])
scen = [("Revenue growth", A["base"]["rev_growth"] + A["downside"]["rev_growth"]),
        ("Adj. EBITDA margin", A["base"]["ebitda_margin"] + A["downside"]["ebitda_margin"]),
        ("Capex (GBP m)", A["base"]["capex"] + A["downside"]["capex"]),
        ("Lease, tax and other cash (GBP m)", A["base"]["other_cash"] + A["downside"]["other_cash"])]
for r, (k, vals) in enumerate(scen, start=16):
    ws.cell(row=r, column=1, value=k)
    for j, v in enumerate(vals, start=2):
        c = ws.cell(row=r, column=j, value=v); c.font = inp
ws["A21"] = "Q4 2026 bridge"; ws["A21"].font = bold
header(ws, 22, ["Item", "Base", "Downside"])
for r, k in enumerate(["revenue", "ebitda", "fcf"], start=23):
    ws.cell(row=r, column=1, value=f"Q4 2026 {k} (GBP m)")
    ws.cell(row=r, column=2, value=A["q4_2026"]["base"][k]).font = inp
    ws.cell(row=r, column=3, value=A["q4_2026"]["downside"][k]).font = inp

# ---------------- History ----------------
h = wb.create_sheet("History")
cols = ["Period", "Revenue", "Gross profit", "Adj. EBITDA", "Net cash interest", "Capex", "Free cash flow",
        "Net debt", "Liquidity", "EBITDA margin", "Net debt / EBITDA", "EBITDA / interest", "Reported net leverage"]
header(h, 1, cols)
fin = {r["period"]: r for r in m["history"]}
src = {"FY2023": (1632.8, 639.2), "FY2024": (1583.9, 583.9), "FY2025": (1257.7, 369.8)}
for i, p in enumerate(["FY2023", "FY2024", "FY2025"], start=2):
    r = fin[p]
    vals = [p, src[p][0], src[p][1], r["adj_ebitda"], r["net_cash_interest"], r["capex"], r["free_cash_flow"], r["net_debt"], r["liquidity"]]
    for j, v in enumerate(vals, start=1): h.cell(row=i, column=j, value=v)
    h.cell(row=i, column=10, value=f"=D{i}/B{i}").number_format = "0.0%"
    h.cell(row=i, column=11, value=f"=H{i}/D{i}").number_format = "0.0x"
    h.cell(row=i, column=12, value=f"=D{i}/E{i}").number_format = "0.00x"
    h.cell(row=i, column=13, value=r["reported_net_leverage"]).number_format = "0.0x"
# LTM
h["A6"] = "9M 2025"; h["B6"] = m["nine_months"]["2025"]["revenue"]; h["D6"] = m["nine_months"]["2025"]["adj_ebitda"]; h["G6"] = m["nine_months"]["2025"]["free_cash_flow"]
h["A7"] = "9M 2026"; h["B7"] = m["nine_months"]["2026"]["revenue"]; h["D7"] = m["nine_months"]["2026"]["adj_ebitda"]; h["G7"] = m["nine_months"]["2026"]["free_cash_flow"]; h["H7"] = m["nine_months"]["2026"]["net_debt"]; h["I7"] = m["nine_months"]["2026"]["liquidity"]
h["A8"] = "LTM Sep-2026"; h["A8"].font = bold
for col in "BDG":
    h[f"{col}8"] = f"={col}4-{col}6+{col}7"
h["H8"] = "=H7"; h["I8"] = "=I7"
h["J8"] = "=D8/B8"; h["J8"].number_format = "0.0%"
h["K8"] = "=H8/D8"; h["K8"].number_format = "0.0x"
h["M8"] = m["nine_months"]["2026"]["reported_net_leverage"]
h["A10"] = "Sources: AML preliminary results FY2023-FY2025; Q3 2025 and Q3 2026 results. See data/sources in the repo."
for c in "ABCDEFGHIJKLM": h.column_dimensions[c].width = 15

# ---------------- Debt ----------------
d = wb.create_sheet("Debt")
header(d, 1, ["Instrument", "Ccy", "Principal (ccy m)", "Principal (GBP m)", "Coupon", "Rate", "Annual interest (GBP m)", "Maturity", "Ranking", "Status"])
stack = [("Senior Secured Notes (USD)", "USD", 1050, f"=C2/{I['fx']}", "10.000% fixed", 0.10, "Mar-2029", "Senior secured", "Outstanding"),
         ("Senior Secured Notes (GBP)", "GBP", 565, "=C3", "10.375% fixed", 0.10375, "Mar-2029", "Senior secured", "Outstanding"),
         ("Senior Secured Term Loan (HPS)", "GBP", 450, "=C4", "SONIA + 6.75%", f"={I['sonia']}+{I['margin']}", "Jul-2031", "First claim on drop-down subsidiary assets", "Drawn Jul-2026"),
         ("Delayed Draw Term Loan (HPS)", "GBP", 100, "=C5", "SONIA + 6.75%", f"={I['sonia']}+{I['margin']}", "Jul-2031", "Same as SSTL", "Undrawn (conditional)"),
         ("Other (leases, inventory financing, local loans)", "GBP", None, None, "", None, "", "", "")]
for i, row in enumerate(stack, start=2):
    for j, v in enumerate(row[:6], start=1): d.cell(row=i, column=j, value=v)
    d.cell(row=i, column=8, value=row[6]); d.cell(row=i, column=9, value=row[7]); d.cell(row=i, column=10, value=row[8])
for i in (2, 3, 4):
    d.cell(row=i, column=7, value=f"=D{i}*F{i}")
d["G5"] = 0; d["G6"] = f"={I['oth']}"
d["A8"] = "Run-rate net interest (GBP m)"; d["A8"].font = bold; d["G8"] = "=SUM(G2:G6)"
d["A9"] = "March 2029 notes (GBP m)"; d["A9"].font = bold; d["D9"] = "=D2+D3"
for c, w in zip("ABCDEFGHIJ", [44, 6, 16, 16, 16, 9, 20, 10, 40, 22]): d.column_dimensions[c].width = w

# ---------------- Projection ----------------
p = wb.create_sheet("Projection")
header(p, 1, ["Line (GBP m)", "Base 2026E", "Base 2027E", "Base 2028E", "Downside 2026E", "Downside 2027E", "Downside 2028E"])
lines = ["Revenue", "Adj. EBITDA", "EBITDA margin", "Net cash interest", "Capex", "Lease, tax, other", "Free cash flow",
         "Net debt (end)", "Liquidity (end)", "Net debt / EBITDA", "EBITDA / interest", "Headroom vs min. liquidity test"]
for i, l in enumerate(lines, start=2): p.cell(row=i, column=1, value=l)
def block(c26, c27, c28, q4col, sc27, sc28):
    # 2026E from 9M 2026 + Q4 bridge
    p[f"{c26}2"] = f"=History!B7+Inputs!{q4col}23"
    p[f"{c26}3"] = f"=History!D7+Inputs!{q4col}24"
    p[f"{c26}5"] = f"={I['int26']}"
    p[f"{c26}8"] = f"=History!G7+Inputs!{q4col}25"
    p[f"{c26}9"] = f"=History!H7-Inputs!{q4col}25"
    p[f"{c26}10"] = f"=History!I7+Inputs!{q4col}25"
    for col, prev, sc in ((c27, c26, sc27), (c28, c27, sc28)):
        p[f"{col}2"] = f"={prev}2*(1+Inputs!{sc}16)"
        p[f"{col}3"] = f"={col}2*Inputs!{sc}17"
        p[f"{col}5"] = "=Debt!$G$8"
        p[f"{col}6"] = f"=Inputs!{sc}18"
        p[f"{col}7"] = f"=Inputs!{sc}19"
        p[f"{col}8"] = f"={col}3-{col}5-{col}6-{col}7"
        p[f"{col}9"] = f"={prev}9-{col}8"
        p[f"{col}10"] = f"={prev}10+{col}8"
    for col in (c26, c27, c28):
        p[f"{col}4"] = f"={col}3/{col}2"; p[f"{col}4"].number_format = "0.0%"
        p[f"{col}11"] = f"={col}9/{col}3"; p[f"{col}11"].number_format = "0.0x"
        p[f"{col}12"] = f"={col}3/{col}5"; p[f"{col}12"].number_format = "0.00x"
        p[f"{col}13"] = f"={col}10-{I['minliq']}"
block("B", "C", "D", "B", "B", "C")
block("E", "F", "G", "C", "D", "E")
p.column_dimensions["A"].width = 32
for c in "BCDEFG": p.column_dimensions[c].width = 15
p["A15"] = "2026E = 9M 2026 reported + Q4 bridge (Inputs). 2027-2028 = analyst scenarios. Net debt rolls with free cash flow; FX on USD debt ignored."

# ---------------- Recovery ----------------
r = wb.create_sheet("Recovery")
r["A1"] = "Illustrative recovery at default (downside 2028E EBITDA)"; r["A1"].font = Font(bold=True, size=12, color=NAVY)
items = [("Stressed EBITDA", "=Projection!G3"), ("Enterprise value net of admin cost", f"=B3*{I['evx']}*(1-{I['adm']})"),
         ("Value in drop-down IP subsidiary", f"=B4*{I['ip']}"), ("Value in rest of group", "=B4-B5"),
         ("HPS term loan claim", "=Debt!D4"), ("2029 notes claim", "=Debt!D9"),
         ("HPS recovered from IP subsidiary", "=MIN(B7,B5)"), ("Residual IP value back to group", "=B5-B9"),
         ("HPS deficiency claim", "=B7-B9"), ("Pool for notes + HPS deficiency", "=B6+B10"),
         ("Notes recovery (after drop-down)", "=MIN(B8,B12*B8/(B11+B8))/B8"),
         ("HPS recovery", "=(B9+MIN(B11,B12*B11/(B11+B8)))/B7"),
         ("Notes recovery before drop-down (RCF GBP170m super senior first)", "=MIN(B8,B4-MIN(170,B4))/B8")]
for i, (k, f) in enumerate(items, start=3):
    r.cell(row=i, column=1, value=k); c = r.cell(row=i, column=2, value=f)
    if "recovery" in k.lower(): c.number_format = "0%"
r.column_dimensions["A"].width = 60; r.column_dimensions["B"].width = 14
r["A17"] = "Assumes the HPS deficiency claim ranks pari passu with the notes on the rest of the group. Illustrative only."

wb.save(os.path.join(HERE, "model", "AML_Credit_Model.xlsx"))
print("saved")
