"""Builds labs/sql/lab_aml_credit.sql from the CSVs in data/ (T-SQL for SSMS)."""
import csv, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: list(csv.DictReader(open(os.path.join(HERE, "data", f), encoding="utf-8")))
A = json.load(open(os.path.join(HERE, "outputs", "model.json")))["assumptions"]
def q(v):
    if v is None or v == "": return "NULL"
    try: float(v); return v
    except ValueError: return "N'" + v.replace("'", "''") + "'"
def ins(table, cols, rows):
    return f"INSERT INTO dbo.{table} ({', '.join(cols)}) VALUES\n" + ",\n".join("  (" + ", ".join(q(r[c]) for c in cols) + ")" for r in rows) + ";\n"
src = D("sources.csv"); fin = D("financials.csv"); debt = D("debt_structure.csv")
for i, r in enumerate(debt): r["debt_id"] = str(i + 1); r["source_id"] = {0:"S1",1:"S1",2:"S8",3:"S8",4:"S8",5:"S7",6:"S12"}[i]
src_map = {"FY2023":"S3","FY2024":"S2","FY2025":"S1","9M2025":"S4","9M2026":"S5"}
for r in fin: r["source_id"] = src_map[r["period"]]
scen = []
for case in ("base", "downside"):
    for i, y in enumerate(A["years"]):
        c = A[case]; scen.append({"case_name": case, "yr": str(y), "rev_growth": str(c["rev_growth"][i]), "ebitda_margin": str(c["ebitda_margin"][i]),
                                  "capex": str(c["capex"][i]), "other_cash": str(c["other_cash"][i])})
q4 = [{"case_name": k, "q4_revenue": str(v["revenue"]), "q4_ebitda": str(v["ebitda"]), "q4_fcf": str(v["fcf"])} for k, v in A["q4_2026"].items()]

header = open(os.path.join(HERE, "src", "sql_lab_body.sql"), encoding="utf-8").read()
parts = header.split("-- @@DATA@@")
data = (ins("aml_sources", ["id","title","date","url","used_for"], src)
        + ins("aml_financials", ["period","period_type","revenue","gross_profit","adj_ebitda","net_cash_interest_paid","capex","free_cash_flow","net_debt","liquidity","reported_net_leverage","wholesale_volumes","source_id"], fin)
        + ins("aml_debt", ["debt_id","instrument","currency","principal_ccy_m","principal_gbp_m","coupon","maturity","ranking","status","source_id"], debt)
        + ins("aml_scenario", ["case_name","yr","rev_growth","ebitda_margin","capex","other_cash"], scen)
        + ins("aml_q4_bridge", ["case_name","q4_revenue","q4_ebitda","q4_fcf"], q4))
os.makedirs(os.path.join(HERE, "labs", "sql"), exist_ok=True)
open(os.path.join(HERE, "labs", "sql", "lab_aml_credit.sql"), "w", encoding="utf-8").write(parts[0] + data + parts[1])
print("sql lab written")
