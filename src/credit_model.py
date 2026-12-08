"""Aston Martin Lagonda - credit model.

Reads the reported figures in data/, builds credit ratios, a FY2026E bridge from
the 9M 2026 results, a 2027-2028 base and downside projection, liquidity runway
against the March 2029 notes, and an illustrative recovery waterfall before and
after the July 2026 drop-down financing. Writes outputs/model.json.

All projection inputs are the analyst's assumptions, not company guidance,
unless stated in ASSUMPTIONS.
"""
import csv, json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "outputs"); os.makedirs(OUT, exist_ok=True)

def read(name):
    with open(os.path.join(HERE, "data", name), newline="") as f:
        return list(csv.DictReader(f))

def num(x):
    return float(x) if x not in ("", None) else None

fin = {r["period"]: {k: (num(v) if k not in ("period", "period_type", "source") else v)
                      for k, v in r.items()} for r in read("financials.csv")}
debt = read("debt_structure.csv")

ASSUMPTIONS = {
    "gbpusd": 1.33,                      # analyst assumption for translating USD notes
    "sonia": 0.0375,                     # analyst assumption
    "sstl_margin": 0.0675,               # reported: SONIA + 6.75%
    "other_interest": 12.0,              # leases, inventory financing, local loans (assumption)
    "q4_2026": {"base": {"revenue": 570.0, "ebitda": 115.0, "fcf": 28.0},
                "downside": {"revenue": 520.0, "ebitda": 90.0, "fcf": 0.0}},
    "years": [2027, 2028],
    "base":     {"rev_growth": [0.08, 0.08], "ebitda_margin": [0.19, 0.21], "capex": [330.0, 330.0], "other_cash": [20.0, 20.0]},
    "downside": {"rev_growth": [-0.05, 0.03], "ebitda_margin": [0.13, 0.14], "capex": [280.0, 280.0], "other_cash": [20.0, 20.0]},
    "min_liquidity_test": 150.0,         # covenant a bank lender would ask for (analyst proposal)
    "recovery": {"ev_multiple": 6.0, "ip_share": 0.35, "admin_cost": 0.05},
}

# ---------- history and LTM ----------
hist = []
for p in ["FY2023", "FY2024", "FY2025"]:
    r = fin[p]
    hist.append({
        "period": p, "revenue": r["revenue"], "adj_ebitda": r["adj_ebitda"],
        "ebitda_margin": round(r["adj_ebitda"] / r["revenue"], 4),
        "gross_margin": round(r["gross_profit"] / r["revenue"], 4),
        "net_debt": r["net_debt"], "liquidity": r["liquidity"],
        "net_leverage": round(r["net_debt"] / r["adj_ebitda"], 2),
        "reported_net_leverage": r["reported_net_leverage"],
        "interest_cover": round(r["adj_ebitda"] / r["net_cash_interest_paid"], 2),
        "free_cash_flow": r["free_cash_flow"], "capex": r["capex"],
        "net_cash_interest": r["net_cash_interest_paid"], "volumes": r["wholesale_volumes"],
    })

fy25, y25, y26 = fin["FY2025"], fin["9M2025"], fin["9M2026"]
ltm = {
    "period": "LTM Sep-2026",
    "revenue": round(fy25["revenue"] - y25["revenue"] + y26["revenue"], 1),
    "adj_ebitda": round(fy25["adj_ebitda"] - y25["adj_ebitda"] + y26["adj_ebitda"], 1),
    "free_cash_flow": round(fy25["free_cash_flow"] - y25["free_cash_flow"] + y26["free_cash_flow"], 1),
    "net_debt": y26["net_debt"], "liquidity": y26["liquidity"],
    "reported_net_leverage": y26["reported_net_leverage"],
}
ltm["net_leverage"] = round(ltm["net_debt"] / ltm["adj_ebitda"], 2)
ltm["ebitda_margin"] = round(ltm["adj_ebitda"] / ltm["revenue"], 4)

# ---------- run-rate interest from the debt stack ----------
A = ASSUMPTIONS
usd_notes = 1050 * 0.10 / A["gbpusd"]
gbp_notes = 565 * 0.10375
sstl = 450 * (A["sonia"] + A["sstl_margin"])
interest_run_rate = round(usd_notes + gbp_notes + sstl + A["other_interest"], 1)
notes_2029 = round(1050 / A["gbpusd"] + 565, 2)

# ---------- projections ----------
def project(case):
    a, q4 = A[case], A["q4_2026"][case]
    fy26 = {
        "year": 2026,
        "revenue": round(y26["revenue"] + q4["revenue"], 1),
        "ebitda": round(y26["adj_ebitda"] + q4["ebitda"], 1),
        "fcf": round(y26["free_cash_flow"] + q4["fcf"], 1),
        "interest": 160.0,  # company guidance, c. GBP160m
    }
    fy26["net_debt"] = round(y26["net_debt"] - q4["fcf"], 1)
    fy26["liquidity"] = round(y26["liquidity"] + q4["fcf"], 1)
    rows = [fy26]
    for i, yr in enumerate(A["years"]):
        prev = rows[-1]
        rev = round(prev["revenue"] * (1 + a["rev_growth"][i]), 1)
        ebitda = round(rev * a["ebitda_margin"][i], 1)
        fcf = round(ebitda - interest_run_rate - a["capex"][i] - a["other_cash"][i], 1)
        rows.append({"year": yr, "revenue": rev, "ebitda": ebitda, "interest": interest_run_rate,
                     "capex": a["capex"][i], "fcf": fcf,
                     "net_debt": round(prev["net_debt"] - fcf, 1),
                     "liquidity": round(prev["liquidity"] + fcf, 1)})
    for r in rows:
        r["net_leverage"] = round(r["net_debt"] / r["ebitda"], 2)
        r["interest_cover"] = round(r["ebitda"] / r["interest"], 2)
        r["liquidity_headroom_vs_test"] = round(r["liquidity"] - A["min_liquidity_test"], 1)
    return rows

proj = {c: project(c) for c in ("base", "downside")}

# ---------- recovery waterfall (illustrative) ----------
def recovery(ebitda, multiple, ip_share, admin, hps_claim, notes_claim, after_dropdown=True):
    ev = ebitda * multiple * (1 - admin)
    if not after_dropdown:
        rcf = 170.0                               # pre-July 2026: super senior RCF first
        rcf_rec = min(rcf, ev); rest = ev - rcf_rec
        notes_rec = min(notes_claim, rest)
        return {"ev": round(ev, 1), "rcf_recovery_pct": round(rcf_rec / rcf, 3),
                "notes_recovery_pct": round(notes_rec / notes_claim, 3)}
    ip_value, group_value = ev * ip_share, ev * (1 - ip_share)
    hps_from_ip = min(hps_claim, ip_value)
    residual_ip = ip_value - hps_from_ip          # flows back to the group
    hps_deficiency = hps_claim - hps_from_ip
    pool = group_value + residual_ip
    total = hps_deficiency + notes_claim          # deficiency shares pari passu (assumption)
    notes_rec = min(notes_claim, pool * notes_claim / total) if total else 0
    hps_rec = hps_from_ip + min(hps_deficiency, pool * hps_deficiency / total) if total else hps_from_ip
    return {"ev": round(ev, 1), "ip_value": round(ip_value, 1), "group_value": round(group_value, 1),
            "hps_recovery_pct": round(hps_rec / hps_claim, 3),
            "notes_recovery_pct": round(notes_rec / notes_claim, 3)}

stress_ebitda = proj["downside"][-1]["ebitda"]
R = A["recovery"]
rec = {
    "stress_ebitda": stress_ebitda,
    "before": recovery(stress_ebitda, R["ev_multiple"], R["ip_share"], R["admin_cost"], 450, notes_2029, after_dropdown=False),
    "after": recovery(stress_ebitda, R["ev_multiple"], R["ip_share"], R["admin_cost"], 450, notes_2029, after_dropdown=True),
}

model = {"assumptions": A, "history": hist, "ltm": ltm, "nine_months": {"2025": y25, "2026": y26},
         "interest_run_rate": interest_run_rate, "notes_2029_gbp": notes_2029,
         "projection": proj, "recovery": rec, "debt": debt}
with open(os.path.join(OUT, "model.json"), "w") as f:
    json.dump(model, f, indent=2)

if __name__ == "__main__":
    print("LTM:", ltm)
    print("interest run-rate:", interest_run_rate, "| 2029 notes GBP:", notes_2029)
    for c in proj:
        for r in proj[c]:
            print(c, r)
    print("recovery:", rec)
