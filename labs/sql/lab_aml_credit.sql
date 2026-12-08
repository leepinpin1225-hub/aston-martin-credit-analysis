/* =====================================================================
   SSMS lab: Aston Martin Lagonda credit analysis
   ---------------------------------------------------------------------
   WHAT THIS PROJECT IS
   A practice credit approval for a hypothetical GBP 100m super senior
   facility to Aston Martin Lagonda (LSE: AML), built from public filings
   to 30 September 2026. It covers the four steps of a credit job:
     1. Credit analysis   - business, financial performance, key credit drivers
     2. Projection        - base and downside cases to the March 2029 maturity
     3. Documentation     - the capital structure and the July 2026 drop-down
     4. Committee         - a recommendation and the terms we would require
   HOW TO RUN
   Open in SQL Server Management Studio and press F5, or run one block at a
   time (highlight + F5). Every table row carries a source_id that points
   to dbo.aml_sources, so each number can be traced to a public document.
   Amounts are GBP millions unless the column says otherwise.
   TABLES
     aml_financials  FY2023-FY2025 and the nine months to Sep-2025 / Sep-2026
     aml_debt        each debt instrument, its price, maturity and ranking
     aml_scenario    the author's 2027-2028 assumptions (base and downside)
     aml_q4_bridge   assumed Q4 2026, to turn nine months into a full 2026
   ===================================================================== */
IF DB_ID('AmlCreditLab') IS NULL CREATE DATABASE AmlCreditLab;
GO
USE AmlCreditLab;
GO
DROP TABLE IF EXISTS dbo.aml_q4_bridge;
DROP TABLE IF EXISTS dbo.aml_scenario;
DROP TABLE IF EXISTS dbo.aml_debt;
DROP TABLE IF EXISTS dbo.aml_financials;
DROP TABLE IF EXISTS dbo.aml_sources;

CREATE TABLE dbo.aml_sources    (id VARCHAR(5) PRIMARY KEY, title NVARCHAR(200), date VARCHAR(10), url NVARCHAR(400), used_for NVARCHAR(300));
CREATE TABLE dbo.aml_financials (period VARCHAR(8) PRIMARY KEY, period_type VARCHAR(6), revenue DECIMAL(10,1), gross_profit DECIMAL(10,1),
                                 adj_ebitda DECIMAL(10,1), net_cash_interest_paid DECIMAL(10,1), capex DECIMAL(10,1), free_cash_flow DECIMAL(10,1),
                                 net_debt DECIMAL(10,1), liquidity DECIMAL(10,1), reported_net_leverage DECIMAL(5,1), wholesale_volumes INT,
                                 source_id VARCHAR(5) REFERENCES dbo.aml_sources(id));
CREATE TABLE dbo.aml_debt       (debt_id INT PRIMARY KEY, instrument NVARCHAR(60), currency CHAR(3), principal_ccy_m DECIMAL(10,1), principal_gbp_m DECIMAL(10,1),
                                 coupon NVARCHAR(30), maturity VARCHAR(10), ranking NVARCHAR(80), status NVARCHAR(60),
                                 source_id VARCHAR(5) REFERENCES dbo.aml_sources(id));
CREATE TABLE dbo.aml_scenario   (case_name VARCHAR(10), yr INT, rev_growth DECIMAL(6,3), ebitda_margin DECIMAL(6,3), capex DECIMAL(10,1), other_cash DECIMAL(10,1),
                                 PRIMARY KEY (case_name, yr));
CREATE TABLE dbo.aml_q4_bridge  (case_name VARCHAR(10) PRIMARY KEY, q4_revenue DECIMAL(10,1), q4_ebitda DECIMAL(10,1), q4_fcf DECIMAL(10,1));
GO
INSERT INTO dbo.aml_sources (id, title, date, url, used_for) VALUES
  (N'S1', N'AML Preliminary Results FY2025 (RNS)', N'2026-02-25', N'https://www.lse.co.uk/rns/AML/preliminary-results-fy2025-ebjam3l50g9hqtg.html', N'FY2025 and FY2024 financials; debt instruments; FY2026 guidance'),
  (N'S2', N'AML Preliminary Results FY2024 (RNS)', N'2025-02-26', N'https://sharesmagazine.co.uk/news/market/LSE20250226070008_5551966/preliminary-results-year-ended-31-december-2024', N'FY2023 revenue; FY2024 free cash flow; FY2023 interest and capex'),
  (N'S3', N'AML Preliminary Results FY2023 (RNS)', N'2024-02-28', N'https://www.lse.co.uk/rns/preliminary-results-year-ended-31-december-2023-55pucpqgk5ljumn.html', N'FY2023 revenue; operating cash flow; free cash flow'),
  (N'S4', N'AML Q3 2025 results (RNS)', N'2025-10-29', N'https://pdf.dfcfw.com/pdf/H22_AN202510291771254294_1.pdf', N'9M 2025 revenue; adjusted EBITDA; net debt'),
  (N'S5', N'AML Q3 2026 results summary (Quartr)', N'2026-10-28', N'https://quartr.com/events/aston-martin-lagonda-global-holdings-plc-aml-q3-2026_o08XFZMt', N'9M 2026 revenue; adjusted EBITDA; free cash flow; FY2026 interest guidance'),
  (N'S6', N'Aston Martin Q3 2026: net debt and liquidity (Electric Vehicles)', N'2026-10-28', N'https://eletric-vehicles.com/aston-martin/aston-martin-gross-margin-hits-37-4-in-q3-on-valhalla-hybrid-deliveries/', N'Net debt GBP1.57bn; liquidity GBP321.6m; leverage 6.7x'),
  (N'S7', N'March 2024 refinancing (Simpson Thacher)', N'2024-03-21', N'https://www.stblaw.com/aston-martin-completes-refinancing-transactions-2024-03-21/', N'2029 notes and RCF at issue'),
  (N'S8', N'New GBP550m debt financing (just-auto)', N'2026-07-22', N'https://www.just-auto.com/news/aston-martin-secures-debt-financing/', N'SSTL and DDTL; RCF and YTC repayment; junior permitted debt'),
  (N'S9', N'New GBP550m debt financing (RNS summary)', N'2026-07-22', N'https://www.investegate.co.uk/announcement/rns/aston-martin-lagonda-global-holdings--aml/new-550-million-debt-financing/9682728', N'Maturity July 2031; pricing SONIA + 6.75%'),
  (N'S10', N'Bondholders threaten action (am-online / FT)', N'2026-08', N'https://www.am-online.com/news/aston-martin-faces-creditor-legal-threat-over-550m-hps-funding-deal', N'Letter before action; disclosure of transferred assets'),
  (N'S11', N'Drop-down of IP to new subsidiary (Motor1)', N'2026-08', N'https://www.motor1.com/news/804024/aston-martin-debt-deal-sale/', N'IP moved to Cayman subsidiary that borrowed from HPS'),
  (N'S12', N'Fitch downgrades secured notes (BondbloX)', N'2026-04', N'https://testbbx2.bondblox.com/news/aston-martins-secured-bonds-downgraded-to-ccc-by-fitch', N'Recovery impact of YTC facility; liquidity GBP178m at Q1 2026'),
  (N'S13', N'Moody''s downgrade to Caa1', N'2025-10-22', N'https://www.lse.co.uk/profiles/c2645sg/?page=11', N'Moody''s CFR Caa1');
INSERT INTO dbo.aml_financials (period, period_type, revenue, gross_profit, adj_ebitda, net_cash_interest_paid, capex, free_cash_flow, net_debt, liquidity, reported_net_leverage, wholesale_volumes, source_id) VALUES
  (N'FY2023', N'annual', 1632.8, 639.2, 305.9, 109.0, 397.0, -360.0, 814.3, 393.0, 2.7, 6620, N'S3'),
  (N'FY2024', N'annual', 1583.9, 583.9, 271.0, 114.9, 400.6, -391.6, 1162.7, 513.7, 4.3, 6030, N'S2'),
  (N'FY2025', N'annual', 1257.7, 369.8, 108.1, 143.0, 341.0, -409.9, 1380.3, 250.3, 12.8, 5448, N'S1'),
  (N'9M2025', N'ytd', 739.6, 209.4, 7.7, NULL, 254.0, -415.0, 1381.0, 248.0, 8.3, 3352, N'S4'),
  (N'9M2026', N'ytd', 1017.3, 358.0, 132.6, NULL, NULL, -225.2, 1570.0, 321.6, 6.7, 3762, N'S5');
INSERT INTO dbo.aml_debt (debt_id, instrument, currency, principal_ccy_m, principal_gbp_m, coupon, maturity, ranking, status, source_id) VALUES
  (1, N'Senior Secured Notes (USD)', N'USD', 1050, 789, N'10.000% fixed', N'Mar-2029', N'Senior secured', N'Outstanding', N'S1'),
  (2, N'Senior Secured Notes (GBP)', N'GBP', 565, 565, N'10.375% fixed', N'Mar-2029', N'Senior secured', N'Outstanding', N'S1'),
  (3, N'Senior Secured Term Loan (HPS)', N'GBP', 450, 450, N'SONIA + 6.75%', N'Jul-2031', N'Senior secured; first claim on assets in new subsidiary', N'Drawn Jul-2026', N'S8'),
  (4, N'Delayed Draw Term Loan (HPS)', N'GBP', 100, 100, N'SONIA + 6.75%', N'Jul-2031', N'Same as SSTL', N'Undrawn', N'S8'),
  (5, N'Permitted junior debt capacity', N'GBP', 100, 100, N'n/a', N'n/a', N'Junior to the HPS financing', N'Capacity only', N'S8'),
  (6, N'Super senior RCF', N'GBP', 170, 170, N'n/a', N'Dec-2028', N'Super senior', N'Repaid and cancelled Jul-2026', N'S7'),
  (7, N'Yew Tree Consortium facility', N'GBP', 50, 50, N'n/a', N'n/a', N'Secured on a previously unencumbered asset', N'£20m drawn; repaid and cancelled Jul-2026', N'S12');
INSERT INTO dbo.aml_scenario (case_name, yr, rev_growth, ebitda_margin, capex, other_cash) VALUES
  (N'base', 2027, 0.08, 0.19, 330.0, 20.0),
  (N'base', 2028, 0.08, 0.21, 330.0, 20.0),
  (N'downside', 2027, -0.05, 0.13, 280.0, 20.0),
  (N'downside', 2028, 0.03, 0.14, 280.0, 20.0);
INSERT INTO dbo.aml_q4_bridge (case_name, q4_revenue, q4_ebitda, q4_fcf) VALUES
  (N'base', 570.0, 115.0, 28.0),
  (N'downside', 520.0, 90.0, 0.0);

GO

/* ---------- 1. Credit analysis: recompute the ratios the company reports ---------- */
-- 1a. Margins, leverage and interest cover by year. Does our net debt / EBITDA match the reported figure?
SELECT period,
       revenue,
       adj_ebitda,
       CAST(100.0 * adj_ebitda / revenue AS DECIMAL(5,1))            AS ebitda_margin_pct,
       free_cash_flow,
       net_debt,
       CAST(net_debt / adj_ebitda AS DECIMAL(5,1))                   AS net_leverage_x,
       reported_net_leverage                                         AS reported_x,
       CAST(adj_ebitda / net_cash_interest_paid AS DECIMAL(5,2))     AS interest_cover_x
FROM dbo.aml_financials
WHERE period_type = 'annual'
ORDER BY period;

-- 1b. Year-on-year change with LAG: what fell further in 2025, revenue or EBITDA? (operating leverage)
SELECT period, revenue, adj_ebitda,
       CAST(100.0 * (revenue    / LAG(revenue)    OVER (ORDER BY period) - 1) AS DECIMAL(6,1)) AS revenue_yoy_pct,
       CAST(100.0 * (adj_ebitda / LAG(adj_ebitda) OVER (ORDER BY period) - 1) AS DECIMAL(6,1)) AS ebitda_yoy_pct,
       wholesale_volumes
FROM dbo.aml_financials
WHERE period_type = 'annual'
ORDER BY period;

-- 1c. Last twelve months to Sep-2026: LTM = FY2025 - 9M2025 + 9M2026.
--     Net debt and liquidity are balance-sheet numbers, so take them at Sep-2026, do not add them up.
WITH p AS (
  SELECT SUM(CASE period WHEN 'FY2025' THEN revenue        WHEN '9M2025' THEN -revenue        WHEN '9M2026' THEN revenue        END) AS ltm_revenue,
         SUM(CASE period WHEN 'FY2025' THEN adj_ebitda     WHEN '9M2025' THEN -adj_ebitda     WHEN '9M2026' THEN adj_ebitda     END) AS ltm_ebitda,
         SUM(CASE period WHEN 'FY2025' THEN free_cash_flow WHEN '9M2025' THEN -free_cash_flow WHEN '9M2026' THEN free_cash_flow END) AS ltm_fcf,
         MAX(CASE period WHEN '9M2026' THEN net_debt  END) AS net_debt_sep26,
         MAX(CASE period WHEN '9M2026' THEN liquidity END) AS liquidity_sep26
  FROM dbo.aml_financials)
SELECT ltm_revenue, ltm_ebitda, ltm_fcf, net_debt_sep26, liquidity_sep26,
       CAST(net_debt_sep26 / ltm_ebitda AS DECIMAL(5,2)) AS ltm_net_leverage_x   -- company reports 6.7x
FROM p;

/* ---------- 2. Debt documents: capital structure and the maturity wall ---------- */
-- 2a. What is outstanding today, ranked from first to last claim?
SELECT instrument, currency, principal_ccy_m, principal_gbp_m, coupon, maturity, ranking, status
FROM dbo.aml_debt
ORDER BY CASE WHEN ranking LIKE 'Super senior%' THEN 1 WHEN ranking LIKE 'Senior secured%' THEN 2 ELSE 3 END, debt_id;

-- 2b. Debt maturing by date, counting only drawn, outstanding debt.
SELECT maturity, SUM(principal_gbp_m) AS drawn_gbp_m, COUNT(*) AS instruments
FROM dbo.aml_debt
WHERE status = 'Outstanding' OR status LIKE 'Drawn%'
GROUP BY maturity
ORDER BY maturity DESC;   -- Mar-2029 first: the wall the committee cares about

-- 2c. Run-rate cash interest from 2027 (USD notes converted at 1.33; HPS loan at SONIA 3.75% + 6.75%; other items GBP 12m).
SELECT CAST(SUM(CASE instrument
                  WHEN 'Senior Secured Notes (USD)'    THEN principal_ccy_m / 1.33 * 0.10000
                  WHEN 'Senior Secured Notes (GBP)'    THEN principal_ccy_m * 0.10375
                  WHEN 'Senior Secured Term Loan (HPS)' THEN principal_ccy_m * (0.0375 + 0.0675)
                  ELSE 0 END) + 12 AS DECIMAL(10,1)) AS run_rate_interest_gbp_m
FROM dbo.aml_debt;

/* ---------- 3. Projection: base and downside, 2026E-2028E ---------- */
-- Step 1: 2026E = nine months reported + an assumed Q4. Step 2: grow revenue, apply the margin, take off interest, capex and other cash.
WITH y26 AS (
  SELECT b.case_name,
         f.revenue + b.q4_revenue           AS revenue,
         f.adj_ebitda + b.q4_ebitda         AS ebitda,
         f.net_debt - b.q4_fcf              AS net_debt,
         f.liquidity + b.q4_fcf             AS liquidity
  FROM dbo.aml_q4_bridge b CROSS JOIN dbo.aml_financials f
  WHERE f.period = '9M2026'),
y27 AS (
  SELECT s.case_name, s.yr,
         y.revenue * (1 + s.rev_growth)                                        AS revenue,
         y.revenue * (1 + s.rev_growth) * s.ebitda_margin                      AS ebitda,
         y.revenue * (1 + s.rev_growth) * s.ebitda_margin - 196.8 - s.capex - s.other_cash AS fcf,
         y.net_debt, y.liquidity
  FROM y26 y JOIN dbo.aml_scenario s ON s.case_name = y.case_name AND s.yr = 2027),
y27b AS (SELECT case_name, yr, revenue, ebitda, fcf, net_debt - fcf AS net_debt, liquidity + fcf AS liquidity FROM y27),
y28 AS (
  SELECT s.case_name, s.yr,
         y.revenue * (1 + s.rev_growth)                                        AS revenue,
         y.revenue * (1 + s.rev_growth) * s.ebitda_margin                      AS ebitda,
         y.revenue * (1 + s.rev_growth) * s.ebitda_margin - 196.8 - s.capex - s.other_cash AS fcf,
         y.net_debt, y.liquidity
  FROM y27b y JOIN dbo.aml_scenario s ON s.case_name = y.case_name AND s.yr = 2028),
proj AS (
  SELECT case_name, yr, revenue, ebitda, fcf, net_debt, liquidity FROM y27b
  UNION ALL
  SELECT case_name, yr, revenue, ebitda, fcf, net_debt - fcf, liquidity + fcf FROM y28)
SELECT case_name, yr,
       CAST(revenue   AS DECIMAL(10,1)) AS revenue,
       CAST(ebitda    AS DECIMAL(10,1)) AS ebitda,
       CAST(fcf       AS DECIMAL(10,1)) AS fcf,
       CAST(net_debt  AS DECIMAL(10,1)) AS net_debt,
       CAST(liquidity AS DECIMAL(10,1)) AS liquidity,
       CAST(net_debt / ebitda AS DECIMAL(5,2)) AS net_leverage_x,
       CAST(ebitda / 196.8    AS DECIMAL(5,2)) AS interest_cover_x,
       /* ---------- 4. Committee tests: which limits break, and when? ---------- */
       CASE WHEN liquidity < 150 THEN 'BREACH' ELSE 'ok' END AS min_liquidity_150,
       CASE WHEN ebitda / 196.8 < 1 THEN 'BREACH' ELSE 'ok' END AS interest_cover_1x
FROM proj
ORDER BY case_name, yr;
-- Base case: liquidity falls to about 128 in 2027 (below 150) and below zero in 2028.
-- Downside: interest cover is below 1.0x in 2027; EBITDA does not cover interest.

/* ---------- 5. Recovery waterfall: what the July 2026 drop-down did to noteholders ---------- */
-- Stressed EBITDA 210.6 (downside 2028E) x 6.0 EV multiple, less 5% administration cost.
-- Before: the GBP 170m super senior RCF is paid first, the notes take the rest.
-- After: 35% of value sits in the new subsidiary, where HPS is paid first; HPS's shortfall shares the rest with the notes.
WITH v AS (SELECT 210.6 * 6.0 * 0.95 AS ev, 1354.5 AS notes, 450.0 AS hps, 0.35 AS ip_share),
w AS (SELECT ev, notes, hps,
             ev * ip_share                                    AS ip_value,
             ev * (1 - ip_share)                              AS group_value,
             CASE WHEN ev * ip_share < hps THEN ev * ip_share ELSE hps END AS hps_from_ip
      FROM v)
SELECT CAST(ev AS DECIMAL(10,1)) AS enterprise_value,
       CAST(100.0 * CASE WHEN ev - 170 > notes THEN notes ELSE ev - 170 END / notes AS DECIMAL(5,1))       AS notes_recovery_before_pct,
       CAST(100.0 * (group_value + ip_value - hps_from_ip) * notes / (notes + hps - hps_from_ip) / notes AS DECIMAL(5,1)) AS notes_recovery_after_pct,
       CAST(100.0 * (hps_from_ip + (group_value + ip_value - hps_from_ip) * (hps - hps_from_ip) / (notes + hps - hps_from_ip)) / hps AS DECIMAL(5,1)) AS hps_recovery_pct
FROM w;
-- Expect about 76% before, 56% after, 97% for HPS. Illustrative: real recoveries depend on the documents and the court.

-- Trace any number back to its source:
SELECT f.period, f.adj_ebitda, s.title, s.url FROM dbo.aml_financials f JOIN dbo.aml_sources s ON s.id = f.source_id ORDER BY f.period;

/* ---------- Interview practice ----------
Q1. Leverage fell from 12.8x at FY2025 to 6.7x at Sep-2026. Is the credit improving?
A1. Only partly. Query 1c shows the drop comes from EBITDA recovering (108 to 233), while net debt rose
    from 1,380 to 1,570 and LTM free cash flow is still about -220. Leverage on a recovering EBITDA can
    improve while the company keeps borrowing; a lender looks at cash flow and liquidity, not only the ratio.
Q2. What is a drop-down financing, and why does it matter to an existing secured lender?
A2. The company moves valuable assets (here, reportedly brand and IP) into a subsidiary outside the
    existing lenders' security, and new lenders lend against them with a first claim. Query 5 shows the
    effect: illustrative noteholder recovery falls from about 76% to 56%. It is allowed when the
    investment and unrestricted-subsidiary baskets in the documents are wide enough, so Legal must check them.
Q3. If you had to lend, which one covenant would you insist on, and why?
A3. A minimum liquidity covenant of GBP 150m, tested monthly. The risk here is running out of cash
    before the March 2029 maturity, not a leverage number; query 3/4 shows liquidity is the first limit to
    break (2027 in the base case). A monthly cash test warns us early, while a leverage covenant would
    move with a recovering EBITDA and could look fine until it is too late.
*/
