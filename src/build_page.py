import json, csv, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(HERE, "outputs", "model.json")))
src = list(csv.DictReader(open(os.path.join(HERE, "data", "sources.csv"))))
t = open(os.path.join(HERE, "src", "page_template.html")).read()
cj = open(os.path.join(HERE, "vendor", "chart.umd.js")).read() if os.path.exists(os.path.join(HERE, "vendor", "chart.umd.js")) else ""
t = t.replace("__CHARTJS__", cj)
t = t.replace("__MODEL__", json.dumps(m)).replace("__SOURCES__", json.dumps(src))
open(os.path.join(HERE, "index.html"), "w").write(t)
print("index.html", len(t))
