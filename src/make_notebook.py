"""Builds labs/python/lab_aml_credit.ipynb (run from the repository root)."""
import nbformat as nbf, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# Python lab: Aston Martin Lagonda credit analysis

**What this project is.** A practice credit approval for a hypothetical £100m super senior facility to Aston Martin Lagonda (LSE: AML), built from public filings to 30 September 2026. The recommendation is **decline as proposed**, and this notebook rebuilds every number behind it.

**What you practise here**
1. **Credit analysis**: recompute margins, leverage, interest cover and LTM figures, and check them against what the company reports.
2. **Projection**: write a small base / downside model to the March 2029 maturity and find the year liquidity breaks.
3. **Sensitivity**: which assumption moves the answer most?
4. **Documentation**: a recovery waterfall before and after the July 2026 drop-down.
5. **Committee**: three interview questions at the end.

**How to run.** Open in JupyterLab from the repository root (the folder that holds `data/`) and run top to bottom. Cells marked **YOUR TURN** have an answer cell straight after them. Amounts are £m."""),
code("""import pandas as pd, numpy as np, os
import matplotlib.pyplot as plt
ROOT = next(r for r in ('.', '..', '../..') if os.path.exists(f'{r}/data/financials.csv'))
fin  = pd.read_csv(f'{ROOT}/data/financials.csv').set_index('period')
debt = pd.read_csv(f'{ROOT}/data/debt_structure.csv')
fin[['revenue', 'adj_ebitda', 'free_cash_flow', 'net_debt', 'liquidity', 'reported_net_leverage']]"""),
md("## 1. Credit analysis\n### 1a. Recompute the ratios and check them against the reported leverage"),
code("""annual = fin[fin.period_type == 'annual'].copy()
annual['ebitda_margin'] = annual.adj_ebitda / annual.revenue
annual['net_leverage']  = annual.net_debt / annual.adj_ebitda
annual['interest_cover'] = annual.adj_ebitda / annual.net_cash_interest_paid
annual['check'] = (annual.net_leverage.round(1) == annual.reported_net_leverage)
annual[['revenue', 'adj_ebitda', 'ebitda_margin', 'net_leverage', 'reported_net_leverage', 'interest_cover', 'check']].round(2)"""),
md("""**Read it like a credit analyst.** In FY2025 revenue fell about 21% but EBITDA fell about 60%: high fixed costs (operating leverage). Interest cover dropped below 1.0x, so EBITDA did not cover cash interest that year.

### 1b. YOUR TURN: build the LTM to September 2026
LTM = FY2025 − 9M 2025 + 9M 2026, for revenue, adjusted EBITDA and free cash flow. Take net debt and liquidity at September 2026 (balance-sheet items are not added up). Then compute net debt / LTM EBITDA; the company reports 6.7x."""),
code("""# YOUR TURN: write ltm = {...} here
"""),
code("""# Answer
flows = ['revenue', 'adj_ebitda', 'free_cash_flow']
ltm = (fin.loc['FY2025', flows] - fin.loc['9M2025', flows] + fin.loc['9M2026', flows]).to_dict()
ltm.update(net_debt=fin.loc['9M2026', 'net_debt'], liquidity=fin.loc['9M2026', 'liquidity'])
ltm['net_leverage'] = ltm['net_debt'] / ltm['adj_ebitda']
{k: round(v, 2) for k, v in ltm.items()}"""),
code("""fig, ax = plt.subplots(figsize=(7, 3.2))
labels = list(annual.index) + ['LTM Sep-26']
ax.bar(labels, list(annual.adj_ebitda) + [ltm['adj_ebitda']], color=['#8FB8DE'] * 3 + ['#056DAE'])
ax.set_ylabel('Adj. EBITDA (£m)')
ax2 = ax.twinx(); ax2.plot(labels, list(annual.net_leverage) + [ltm['net_leverage']], color='#002D72', marker='o')
ax2.set_ylabel('Net debt / EBITDA (x)'); ax.set_title('EBITDA fell in 2025; leverage peaked'); plt.show()"""),
md("## 2. Debt documents: what is owed, at what price, and when\n### 2a. Run-rate cash interest from 2027"),
code("""GBPUSD, SONIA, MARGIN, OTHER = 1.33, 0.0375, 0.0675, 12.0
interest = 1050 / GBPUSD * 0.10 + 565 * 0.10375 + 450 * (SONIA + MARGIN) + OTHER
notes_2029 = 1050 / GBPUSD + 565
print(f'Run-rate interest: £{interest:.1f}m a year;  notes due Mar-2029: £{notes_2029:.1f}m')
debt[['instrument', 'principal_gbp_m', 'coupon', 'maturity', 'ranking', 'status']]"""),
md("""**YOUR TURN.** SONIA falls to 3.0%. How much interest does that save a year? (Only the HPS loan floats.)"""),
code("""# YOUR TURN
"""),
code("""# Answer: 450 x 0.75% = about £3.4m a year. The notes are fixed-rate, so rate cuts barely help this credit.
450 * (0.0375 - 0.030)"""),
md("## 3. Projection to the 2029 maturity\n2026E = nine months reported + an assumed Q4. For 2027 and 2028: revenue × (1 + growth), EBITDA = revenue × margin, free cash flow = EBITDA − interest − capex − other cash items. Free cash flow changes net debt and liquidity one for one."),
code("""CASES = {
    'base':     dict(q4=(570, 115, 28), growth=(0.08, 0.08),  margin=(0.19, 0.21), capex=330, other=20),
    'downside': dict(q4=(520,  90,  0), growth=(-0.05, 0.03), margin=(0.13, 0.14), capex=280, other=20),
}
def project(case, interest=interest, min_liq=150):
    c = CASES[case] if isinstance(case, str) else case
    nm = fin.loc['9M2026']
    rev, ebitda, fcf = nm.revenue + c['q4'][0], nm.adj_ebitda + c['q4'][1], c['q4'][2]
    nd, liq = nm.net_debt - fcf, nm.liquidity + fcf
    rows = [dict(year=2026, revenue=rev, ebitda=ebitda, fcf=nm.free_cash_flow + fcf, net_debt=nd, liquidity=liq)]
    for i, yr in enumerate((2027, 2028)):
        rev *= 1 + c['growth'][i]; ebitda = rev * c['margin'][i]
        fcf = ebitda - interest - c['capex'] - c['other']; nd -= fcf; liq += fcf
        rows.append(dict(year=yr, revenue=rev, ebitda=ebitda, fcf=fcf, net_debt=nd, liquidity=liq))
    df = pd.DataFrame(rows).set_index('year')
    df['net_leverage'] = df.net_debt / df.ebitda
    df['interest_cover'] = df.ebitda / np.where(df.index == 2026, 160, interest)
    df['below_floor'] = df.liquidity < min_liq
    return df.round(2)
base, down = project('base'), project('downside')
base"""),
code("down"),
code("""fig, ax = plt.subplots(figsize=(7, 3.2))
x = ['Sep-26', 'Dec-26', 'Dec-27', 'Dec-28']
ax.plot(x, [ltm['liquidity'], *base.liquidity], marker='o', color='#056DAE', label='Base')
ax.plot(x, [ltm['liquidity'], *down.liquidity], marker='o', color='#C8102E', label='Downside')
ax.axhline(150, ls='--', color='grey', label='£150m floor'); ax.axhline(0, color='black', lw=0.6)
ax.set_title('Liquidity runs out before the Mar-2029 notes'); ax.set_ylabel('£m'); ax.legend(); plt.show()"""),
md("""**YOUR TURN.** Write a function `first_breach(df, floor)` that returns the first year liquidity is below `floor` (or `None`). Test it on both cases with floors of 150 and 0."""),
code("""# YOUR TURN
"""),
code("""# Answer
def first_breach(df, floor):
    hit = df.index[df.liquidity < floor]
    return int(hit[0]) if len(hit) else None
{c: {f: first_breach(project(c), f) for f in (150, 0)} for c in CASES}"""),
md("## 4. Sensitivity: which assumption moves 2028 liquidity most?\nA committee will push on your assumptions. Show how 2028 liquidity changes with the 2028 EBITDA margin and capex, holding the rest of the base case."),
code("""margins = [0.15, 0.18, 0.21, 0.24, 0.27]
capexes = [250, 290, 330, 370]
grid = pd.DataFrame(index=[f'{m:.0%}' for m in margins], columns=capexes, dtype=float)
for m in margins:
    for cx in capexes:
        c = dict(CASES['base'], margin=(0.19, m), capex=cx)
        grid.loc[f'{m:.0%}', cx] = project(c).loc[2028, 'liquidity']
grid.index.name = '2028 margin \\\\ capex'
grid.round(0).style.background_gradient(cmap='RdBu', vmin=-300, vmax=300).format('{:.0f}')"""),
md("""**Read it.** Even at a 27% margin (above anything the company has reported) with capex cut to £250m, 2028 liquidity is only about £240m, against £1.35bn of notes due three months later. The credit question is **refinancing**, not one year's cash flow."""),
md("## 5. Recovery: what the July 2026 drop-down did to noteholders\nStressed EBITDA (downside 2028E) × an EV multiple, less administration costs. **Before**: the £170m super senior RCF is paid first, the notes take the rest. **After**: part of the value sits in the new subsidiary where HPS has the first claim; any HPS shortfall shares the rest of the value with the notes (an assumption, stated)."),
code("""def recovery(stress_ebitda=down.loc[2028, 'ebitda'], ev_multiple=6.0, ip_share=0.35, admin=0.05, notes=notes_2029, hps=450.0):
    ev = stress_ebitda * ev_multiple * (1 - admin)
    before = min(notes, max(0, ev - 170)) / notes
    ip, group = ev * ip_share, ev * (1 - ip_share)
    hps_ip = min(hps, ip); deficiency = hps - hps_ip; pool = group + ip - hps_ip
    after = min(notes, pool * notes / (notes + deficiency)) / notes
    hps_rec = (hps_ip + pool * deficiency / (notes + deficiency)) / hps
    return dict(ev=round(ev, 1), notes_before=round(before, 3), notes_after=round(after, 3), hps=round(hps_rec, 3))
recovery()"""),
md("**YOUR TURN.** At what share of value in the new subsidiary (`ip_share`) does HPS get fully covered from that subsidiary alone? What happens to noteholders as `ip_share` rises?"),
code("""# YOUR TURN
"""),
code("""# Answer: HPS is fully covered once ip_share x EV >= 450, i.e. ip_share >= 450 / EV.
ev = recovery()['ev']; print(f'Break-even ip_share: {450 / ev:.0%}')
pd.DataFrame({s: recovery(ip_share=s) for s in (0.2, 0.35, 0.5)}).T"""),
md("""## 6. The committee answer in one paragraph
Decline the £100m facility as proposed. Net leverage is about 6.7x on LTM EBITDA of £233m, free cash flow is still about −£220m, and in the base case liquidity falls below £150m in 2027 and runs out in 2028, before £1.35bn of notes mature in March 2029. In the downside, EBITDA does not cover interest in 2027. The July 2026 drop-down shows new money can rank ahead of existing secured lenders. We would reconsider only a 12–18 month, super senior, asset-backed facility with a £150m minimum-liquidity covenant tested monthly and a blocker on further drop-downs.

---
## Interview practice

**Q1. Walk me through how you built the LTM numbers, and why you did not add up net debt.**
LTM = FY2025 − 9M 2025 + 9M 2026 for income and cash-flow items, because they are flows over a period. Net debt and liquidity are balance-sheet amounts at a date, so I took them at 30 September 2026. Net debt of £1,570m over LTM EBITDA of £233m gives 6.7x, the same as the company reports, which tells me the inputs are consistent.

**Q2. Your sensitivity shows liquidity improves a lot with a higher margin. Why still decline?**
Because the answer does not depend on one year's cash flow. Even the best cell in the grid leaves only about £240m of liquidity against £1.35bn of notes due in March 2029, so the company must refinance, and its last new money cost SONIA + 6.75% from private credit with a first claim ahead of the notes. A short-dated facility that matures well before 2029, with a monthly liquidity test, is the only structure where we are not taking the refinancing risk.

**Q3. What does the recovery analysis tell a lender about documentation?**
That the documents decide who gets paid, not only the numbers. With the same enterprise value, moving brand and IP into a new subsidiary cut illustrative noteholder recovery from about 76% to 56% and gave HPS about 97%. So before lending I would ask Legal how much value can still leave the credit group through the investment and unrestricted-subsidiary baskets, and require a blocker on transfers of material IP.

*Practice project by Jane Lee from public company disclosures and press reports. Not affiliated with Citi or Aston Martin. Not investment advice.*"""),
]
nb = nbf.v4.new_notebook(); nb.cells = cells
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
os.makedirs(os.path.join(HERE, "labs", "python"), exist_ok=True)
nbf.write(nb, os.path.join(HERE, "labs", "python", "lab_aml_credit.ipynb"))
print("notebook written")
