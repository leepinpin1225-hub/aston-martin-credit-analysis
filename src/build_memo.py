"""Builds memo/AML_Credit_Memo.pdf: 2-page credit memo + 1-page documentation review."""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(HERE, "outputs", "model.json")))
OUT = os.path.join(HERE, "memo"); os.makedirs(OUT, exist_ok=True)
NAVY, BLUE, LIGHT, GREY = colors.HexColor("#002D72"), colors.HexColor("#056DAE"), colors.HexColor("#E8F1FA"), colors.HexColor("#6B7280")

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, textColor=NAVY, spaceAfter=2, leading=18)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, textColor=NAVY, spaceBefore=6, spaceAfter=3)
B = ParagraphStyle("b", fontName="Helvetica", fontSize=8.6, leading=11.2)
S = ParagraphStyle("s", fontName="Helvetica", fontSize=7, leading=9, textColor=GREY)
BOX = ParagraphStyle("box", parent=B, fontSize=8.8, leading=11.6, textColor=colors.white)

def f0(x): return f"{x:,.0f}"
def fx(x): return f"{x:.1f}x"
def pct(x): return f"{x*100:.0f}%"

def table(data, widths, header=True, zebra=True, align_right=True):
    t = Table(data, colWidths=widths)
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", 7.8), ("ALIGN", (1, 0), (-1, -1), "RIGHT" if align_right else "LEFT"),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
          ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#D5DAE1"))]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 7.8)]
    t.setStyle(TableStyle(st)); return t

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 6.5); c.setFillColor(GREY)
    c.drawString(15 * mm, 9 * mm, "Practice credit memo by Jane Lee, built from public company disclosures and press reports. Not affiliated with Citi or Aston Martin. Not investment advice.")
    c.drawRightString(195 * mm, 9 * mm, f"Page {d.page}")
    c.setFillColor(NAVY); c.rect(15 * mm, 287 * mm, 180 * mm, 1.2 * mm, fill=1, stroke=0)
    c.restoreState()

doc = SimpleDocTemplate(os.path.join(OUT, "AML_Credit_Memo.pdf"), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=15 * mm,
                        title="Aston Martin Lagonda - Credit Approval Memo (practice)", author="Jane Lee")
st = []
h, l, pb, pd = m["history"], m["ltm"], m["projection"]["base"], m["projection"]["downside"]
st.append(Paragraph("Credit Approval Memo: Aston Martin Lagonda Global Holdings plc", H1))
st.append(Paragraph("Borrower: UK ultra-luxury car maker (LSE: AML) | Data to 30 September 2026 | Request reviewed: participation in a new £100m super senior working-capital facility (hypothetical)", S))
st.append(Spacer(1, 4))

rec = Table([[Paragraph(
    "<b>Recommendation: DECLINE as proposed; reconsider only as a short-dated, super senior, asset-backed facility with tight documentation.</b> "
    f"Internal rating view: <b>CCC+</b>, in line with the agencies (Moody's Caa1 CFR; S&amp;P and Fitch CCC+ / CCC). "
    f"Net leverage is <b>{fx(l['net_leverage'])}</b> on LTM EBITDA of £{f0(l['adj_ebitda'])}m, free cash flow is still negative (£{f0(l['free_cash_flow'])}m LTM), "
    f"and our base case runs out of liquidity in 2028, before <b>£{f0(m['notes_2029_gbp'])}m</b> of secured notes mature in March 2029.", BOX)]], colWidths=[180 * mm])
rec.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
st.append(rec)

st.append(Paragraph("1. Business overview", H2))
st.append(Paragraph(
    "Aston Martin builds about 5,000-6,000 cars a year: core sports and GT models, the DBX SUV, and low-volume Specials such as the Valhalla. "
    "Profit depends on volume, mix and pricing. In 2025 revenue fell 21% to £1,258m as volumes dropped 10% and Specials deliveries slowed; "
    "US tariffs and weak China demand hit both. In the first nine months of 2026 revenue recovered 38% to £1,017m and gross margin reached 35.2%, "
    "driven by Valhalla deliveries.", B))

st.append(Paragraph("2. Key credit drivers", H2))
drivers = [["Driver", "Why it matters", "Current read"],
           ["Volume and mix", "Specials carry the highest prices; one model drives the year", "Improving: 9M-26 volumes +12%, mix richer"],
           ["Cash burn vs. capex", "Capex of £300m+ a year on top of ~£160-200m interest", f"Weak: LTM FCF £{f0(l['free_cash_flow'])}m"],
           ["Refinancing access", f"£{f0(m['notes_2029_gbp'])}m notes due Mar-2029; HY market access needed", "Weak: last deal was private credit at SONIA+6.75%"],
           ["Shareholder support", "Yew Tree Consortium has injected equity repeatedly", "Supportive but not committed"]]
st.append(table([[Paragraph(c, B) if i else c for c in row] for i, row in enumerate(drivers)], [32 * mm, 80 * mm, 68 * mm], align_right=False))

st.append(Paragraph("3. Financial summary (£m)", H2))
rows = [["", "FY2023", "FY2024", "FY2025", "LTM Sep-26"],
        ["Revenue"] + [f0(x["revenue"]) for x in h] + [f0(l["revenue"])],
        ["Adj. EBITDA"] + [f0(x["adj_ebitda"]) for x in h] + [f0(l["adj_ebitda"])],
        ["EBITDA margin"] + [pct(x["ebitda_margin"]) for x in h] + [pct(l["ebitda_margin"])],
        ["Free cash flow"] + [f0(x["free_cash_flow"]) for x in h] + [f0(l["free_cash_flow"])],
        ["Net debt"] + [f0(x["net_debt"]) for x in h] + [f0(l["net_debt"])],
        ["Liquidity"] + [f0(x["liquidity"]) for x in h] + [f0(l["liquidity"])],
        ["Net debt / EBITDA"] + [fx(x["net_leverage"]) for x in h] + [fx(l["net_leverage"])],
        ["EBITDA / net cash interest"] + [f"{x['interest_cover']:.2f}x" for x in h] + ["n/a"]]
t = table(rows, [31 * mm, 15 * mm, 15 * mm, 15 * mm, 17 * mm])
img = Image(os.path.join(HERE, "outputs", "chart_leverage.png"), width=86 * mm, height=45 * mm)
st.append(Table([[t, img]], colWidths=[94 * mm, 86 * mm], style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
st.append(Paragraph("Ratios recomputed from reported figures and match the company's reported adjusted net leverage (2.7x, 4.3x, 12.8x, 6.7x). LTM = FY2025 - 9M-25 + 9M-26.", S))

st.append(PageBreak())
st.append(Paragraph("4. Projections: base and downside (£m)", H2))
st.append(Paragraph(
    f"2026E bridges the reported nine months with an assumed Q4 (company guides FY2026 net cash interest of c. £160m). "
    f"From 2027 interest runs at £{f0(m['interest_run_rate'])}m: the 2029 notes, the new HPS term loan at SONIA + 6.75%, and other debt. "
    "Base case: revenue +8% a year and EBITDA margin rising to 21%. Downside: revenue -5% in 2027 and margins of 13-14%, closer to 2025.", B))
pr = [["", "Base 26E", "Base 27E", "Base 28E", "Down 26E", "Down 27E", "Down 28E"]]
for lab, k, fn in [("Revenue", "revenue", f0), ("Adj. EBITDA", "ebitda", f0), ("Free cash flow", "fcf", f0), ("Net debt", "net_debt", f0),
                   ("Liquidity", "liquidity", f0), ("Net debt / EBITDA", "net_leverage", fx), ("EBITDA / interest", "interest_cover", lambda v: f"{v:.2f}x")]:
    pr.append([lab] + [fn(r[k]) for r in pb] + [fn(r[k]) for r in pd])
st.append(table(pr, [38 * mm] + [23.6 * mm] * 6))
st.append(Spacer(1, 4))
img2 = Image(os.path.join(HERE, "outputs", "chart_liquidity.png"), width=92 * mm, height=48 * mm)
txt = Paragraph(
    f"<b>What the numbers say.</b> Even in the base case leverage only falls to {fx(pb[-1]['net_leverage'])} by 2028 and interest cover stays below 2.0x. "
    f"Free cash flow stays negative, so liquidity drops below a £150m floor in 2027 and is exhausted in 2028. "
    f"In the downside, interest cover falls below 1.0x in 2027. The company needs new money or a refinancing well before March 2029, "
    "and its July 2026 financing shows that new money now comes in ahead of existing lenders.", B)
st.append(Table([[img2, txt]], colWidths=[94 * mm, 86 * mm], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))

st.append(Paragraph("5. Risks and mitigants", H2))
risks = [["Risk", "Mitigant", "Residual"],
         ["Cash burn continues through 2028", "Capex cut to c. £300m; cost programme (c. £40m a year)", "High"],
         ["2029 maturity wall (£1.35bn)", "Brand value; shareholder support; private credit access", "High"],
         ["Subordination by new money (drop-downs)", "Tight liens, investments and unrestricted-subsidiary terms", "High"],
         ["Product execution (Valhalla, new models)", "9M-26 margin recovery to 35%", "Medium"],
         ["US tariffs, China demand, USD debt FX", "Pricing power; partial natural hedge on US sales", "Medium"]]
st.append(table([[Paragraph(c, B) if i else c for c in row] for i, row in enumerate(risks)], [62 * mm, 92 * mm, 26 * mm], align_right=False))

st.append(Paragraph("6. If the relationship requires exposure: minimum terms", H2))
st.append(Paragraph(
    "Tenor of 12-18 months, maturing well before March 2029; super senior ranking with first-lien security over receivables and finished-vehicle inventory "
    "(borrowing base, cash dominion); minimum liquidity covenant of £150m tested monthly; no further liens, drop-downs or unrestricted-subsidiary designations "
    "without lender consent; cross-default to the notes and the HPS term loan; monthly reporting of cash and order book.", B))

st.append(PageBreak())
st.append(Paragraph("Documentation review: capital structure and the July 2026 drop-down", H1))
st.append(Paragraph("Summary term sheet (from company announcements and press reports; full indenture and facility agreement not reviewed)", S))
ts = [["Instrument", "Amount", "Price", "Maturity", "Ranking / security", "Status"],
      ["Senior Secured Notes (USD)", "$1,050m", "10.000%", "Mar-2029", "Senior secured, shared collateral", "Outstanding"],
      ["Senior Secured Notes (GBP)", "£565m", "10.375%", "Mar-2029", "Senior secured, shared collateral", "Outstanding"],
      ["Senior Secured Term Loan (HPS)", "£450m", "SONIA+6.75%", "Jul-2031", "First claim on assets in new subsidiary + other assets", "Drawn Jul-26"],
      ["Delayed Draw Term Loan (HPS)", "£100m", "SONIA+6.75%", "Jul-2031", "Same; reportedly conditional on brand deal", "Undrawn"],
      ["Junior debt capacity", "£100m", "-", "-", "Junior to HPS financing", "Capacity"],
      ["Super senior RCF", "£170m", "-", "Dec-2028", "Super senior", "Repaid, cancelled"],
      ["Yew Tree Consortium facility", "£50m", "-", "-", "Secured on unencumbered asset", "£20m repaid, cancelled"]]
st.append(table([[Paragraph(c, B) if i and j in (0, 4) else c for j, c in enumerate(row)] for i, row in enumerate(ts)], [42 * mm, 17 * mm, 21 * mm, 17 * mm, 58 * mm, 25 * mm], align_right=False))

st.append(Paragraph("What happened", H2))
st.append(Paragraph(
    "In July 2026 the group borrowed £450m (plus £100m delayed draw) from funds led by HPS, secured on assets placed in a newly incorporated subsidiary "
    "together with certain other assets. Press reports say key brand and naming rights moved to a Cayman Islands subsidiary outside the noteholders' "
    "collateral, which then borrowed from HPS. Proceeds repaid the £170m super senior RCF and the £20m Yew Tree facility. Bondholders owed about £1.3bn "
    "sent a letter before action, arguing the transfer moved prime collateral out of their reach. This is a <b>drop-down financing</b>: new money "
    "gets a first claim on value that existing secured lenders thought they shared.", B))

rec_img = Image(os.path.join(HERE, "outputs", "chart_recovery.png"), width=70 * mm, height=43 * mm)
r = m["recovery"]
rtxt = Paragraph(
    f"<b>Recovery impact (illustrative).</b> At a {m['assumptions']['recovery']['ev_multiple']:.0f}x multiple on downside 2028 EBITDA of £{f0(r['stress_ebitda'])}m "
    f"(EV £{f0(r['after']['ev'])}m after 5% costs), with {pct(m['assumptions']['recovery']['ip_share'])} of value sitting in the IP subsidiary, "
    f"noteholder recovery falls from about {pct(r['before']['notes_recovery_pct'])} to {pct(r['after']['notes_recovery_pct'])}, while HPS recovers about "
    f"{pct(r['after']['hps_recovery_pct'])}. Fitch had already cut the notes' recovery rating when the Yew Tree facility was secured on an unencumbered asset.", B)
st.append(Table([[rec_img, rtxt]], colWidths=[74 * mm, 106 * mm], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))

st.append(Paragraph("Incurrence vs. maintenance covenants", H2))
st.append(Paragraph(
    "High-yield notes usually carry only <b>incurrence</b> covenants: they are tested when the company does something (adds debt, grants a lien, makes an investment, "
    "designates an unrestricted subsidiary). Baskets in those covenants can permit a drop-down. Bank loans more often add <b>maintenance</b> covenants tested every "
    "quarter (leverage, minimum liquidity), which warn the lender earlier. For a new bank facility here, a monthly minimum-liquidity test matters more than leverage.", B))

st.append(Paragraph("What I would ask Legal to check", H2))
qs = [["Clause", "Question for Legal"],
      ["Investments / unrestricted subsidiaries", "How much value can still move outside the credit group? Is there a blocker on transferring material IP?"],
      ["Permitted liens and debt baskets", "After HPS and the £100m junior capacity, what secured debt can still rank ahead of a new facility?"],
      ["Asset sales and the brand transaction", "Does the reported branding-rights sale trigger an asset-sale offer, and where do the proceeds go?"],
      ["Cross-default and acceleration", "If bondholders sue and win, could the HPS loan or the notes accelerate, and what would that do to our facility?"]]
st.append(table([[Paragraph(c, B) if i else c for c in row] for i, row in enumerate(qs)], [52 * mm, 128 * mm], align_right=False))
st.append(Spacer(1, 3))
st.append(Paragraph("Sources: AML preliminary results FY2023-FY2025, Q3 2025 and Q3 2026 results; March 2024 refinancing; July 2026 £550m financing announcement; "
                    "press reports (just-auto, Motor1, am-online, BondbloX) and rating agency actions. Full list in data/sources.csv.", S))

doc.build(st, onFirstPage=footer, onLaterPages=footer)
print("memo ok")
