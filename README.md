# Aston Martin Lagonda: credit approval memo (practice project)

**Question:** should a bank lend a hypothetical £100m super senior working-capital facility to Aston Martin Lagonda (LSE: AML)?
**Answer:** **decline as proposed.** Reconsider only a 12–18 month, super senior, asset-backed facility with a £150m minimum-liquidity covenant tested monthly and a blocker on further drop-downs. Internal view CCC+.

Built from public company disclosures and press reports to 30 September 2026.

| | |
|---|---|
| Net debt / LTM adj. EBITDA | **6.7x** (£1,570m / £233m), matching the reported figure |
| LTM free cash flow | **−£220m** |
| Notes due March 2029 | **£1,354m** at 10.0% / 10.375% |
| Base case | liquidity below £150m in 2027, below zero in 2028 |
| Downside | EBITDA / interest below 1.0x in 2027 |
| July 2026 drop-down | illustrative noteholder recovery **76% → 56%** |

## What is in the repository

| Credit task | Where |
|---|---|
| **Interactive memo** (sliders for scenarios and recovery) | [`index.html`](index.html), live with GitHub Pages |
| **Credit analysis**: business, financials, key credit drivers | `index.html` section 1; `memo/AML_Credit_Memo.pdf` page 1 |
| **Projection model** with live Excel formulas | `model/AML_Credit_Model.xlsx` (Inputs, History, Debt, Projection, Recovery) |
| **Debt documents**: capital structure, drop-down, covenants, questions for Legal | `memo/AML_Credit_Memo.pdf` page 3; `index.html` section 3 |
| **Credit committee pack** (3 slides with speaker notes) | `slides/AML_Credit_Committee_Pack.pptx` |
| **Labs** to rebuild every number | `labs/sql/lab_aml_credit.sql` (SSMS), `labs/python/lab_aml_credit.ipynb` (Jupyter) |
| Data, every row with a source | `data/financials.csv`, `data/debt_structure.csv`, `data/sources.csv` |

## Method
- **LTM** = FY2025 − 9M 2025 + 9M 2026 for flows; net debt and liquidity at 30 September 2026.
- **Interest run-rate** from 2027: USD notes at 10.0% (converted at 1.33), GBP notes at 10.375%, HPS term loan at SONIA 3.75% + 6.75%, other £12m ≈ **£197m a year**.
- **2026E** = reported nine months + an assumed Q4. **2027–28** scenarios: base (revenue +8% a year, EBITDA margin 19% → 21%, capex £330m) and downside (−5% then +3%, 13% → 14%, capex £280m).
- **Recovery**: stressed EBITDA × 6.0x less 5% costs. Before July 2026 the £170m super senior RCF ranks first; after, 35% of value sits in the new subsidiary where HPS ranks first, and the HPS shortfall shares the rest with the notes (stated assumption).

## Rebuild
```bash
pip install pandas numpy matplotlib openpyxl reportlab
python src/credit_model.py      # outputs/model.json
python src/build_excel.py       # model/AML_Credit_Model.xlsx
python src/charts.py            # outputs/*.png
python src/build_memo.py        # memo/AML_Credit_Memo.pdf
python src/build_page.py        # index.html
python src/make_sql.py          # labs/sql/lab_aml_credit.sql
python src/make_notebook.py     # labs/python/lab_aml_credit.ipynb
node   src/build_slides.js      # slides/AML_Credit_Committee_Pack.pptx (needs pptxgenjs)
```

## Limits
Projections are the author's assumptions, not company guidance. The full indenture and facility agreement were not reviewed; the documentation analysis relies on company announcements and press reports. Recovery figures are illustrative.

*Practice project by Jane Lee. Not affiliated with Citi or Aston Martin. Not investment advice.*
