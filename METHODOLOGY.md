# Methodology

This file explains every number in the kit. The Excel model, `brsr_kit.py` and the notebook use the same rules and give the same results (largest difference 0.0001).

## 1. What BRSR Core asks for

- **BRSR.** The top 1,000 listed entities by market capitalisation file a Business Responsibility and Sustainability Report with the annual report. Format: SEBI Master Circular for LODR (30 January 2026), Section IV-B, Annexure 16, first set by circular SEBI/HO/CFD/CMD-2/P/CIR/2021/562 (10 May 2021).
- **BRSR Core.** A subset of KPIs under nine attributes, in Annexure 17A. First set by circular SEBI/HO/CFD/CFD-SEC-2/P/CIR/2023/122 (12 July 2023).
- **Assessment or assurance.** Top 150 from FY2023-24, top 250 from FY2024-25, top 500 from FY2025-26 and top 1,000 from FY2026-27 (Master Circular para 2.4.2, as revised by circular 2025/42 of 28 March 2025).
- **How to measure.** From FY2024-25, assessment or assurance follows the Industry Standards Forum's standards (circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177, 20 December 2024). The ISF Industry Standards Note on BRSR Core sets the rules I test below.
- **Value chain.** Partners each 2% or more of purchases or sales by value; disclosure may stop at 75% coverage (Master Circular para 3.1). Voluntary for the top 250 from FY2025-26; assessment or assurance voluntary from FY2026-27 (paras 3.4.1 and 3.4.2).

## 2. Data

Source: Atul Ltd Annual Report 2025-26, standalone.

| Data | Pages |
|---|---|
| BRSR Section A (entity, boundary) | 118 to 120 |
| Openness of business, payables | 127 |
| Wellbeing spend | 130 |
| Safety incidents | 133 |
| Wages by gender | 136 |
| POSH complaints | 137 |
| Energy and water | 138 to 139 |
| Emissions (Scope 1 and 2) | 140 |
| Waste | 141 |
| MSME sourcing and wages by location | 145 |
| Data breaches | 148 |
| Independent assurance statement (DQS) | 149 to 152 |
| Balance sheet and statement of profit and loss | 178 to 179 |

Every value in `data/brsr_core_reported.csv` has its page and BRSR reference.

## 3. Denominators

| Basis | FY2025-26 | FY2024-25 | How |
|---|---|---|---|
| Revenue from operations (INR mn) | 55,635.7 | 50,746.9 | INR crore x 10, from p179. Other income excluded, as the ISF note asks |
| PPP revenue (US$ mn) | 2,735.3 | 2,494.9 | INR mn / PPP factor 20.34 (assumption A1) |
| Output (MT) | 539,442 | 574,878 | Implied from the energy per tonne ratio (assumptions A2, A3) |

The ISF note defines PPP revenue as INR revenue divided by the IMF PPP conversion factor (its example: INR 10,000 mn / 22.4 = US$ 446 mn). So an intensity per US$ mn PPP is larger than the per-rupee intensity, by the factor.

## 4. Assumptions

| ID | Assumption | Value | Why |
|---|---|---|---|
| A1 | PPP factor for both years | 20.34 | Implied by Atul's own ratios (126.34 / 6.21). Replace with the IMF value when filing |
| A2 | Output FY2025-26 | 539,442 MT | 6,942,624 GJ / 12.87 GJ per MT. Atul does not state output |
| A3 | Output FY2024-25 | 574,878 MT | 9,416,501 GJ / 16.38 GJ per MT |
| A4 | Tolerance | 2% | Two-decimal rounding can move a ratio by about 1% |
| A5 | Swing threshold | 25% | Assurers ask about large swings first. Shares in % use 5 percentage points |
| A6 | Total purchases | INR 3,086.55 crore | Materials plus stock-in-trade (p179). Services left out |
| A7 | Value chain partners | Illustrative | Atul does not publish partner shares |

Because output is implied from energy, the energy per tonne ratio matches by construction. Per-tonne tests for GHG, water and waste check that the metrics are consistent with each other.

## 5. Checks

### 5.1 Intensity ratios
Recomputed = numerator / denominator. Variance = reported / recomputed - 1. A finding is a variance above 2%. Numerators: Scope 1+2 for GHG, total water consumption for water, total energy for energy, total waste generated for waste. When a ratio is a finding, the kit tests three causes:

1. The previous year's denominator (does numerator / previous denominator give the reported figure?).
2. Withdrawal used instead of consumption (water only).
3. PPP applied the wrong way (does the reported PPP ratio equal the per-rupee ratio divided by a factor?).

### 5.2 Totals and balances
Nine sums (S1 to S9) and two balances (B1: withdrawal less discharge equals consumption; B2: recovered plus disposed is not more than generated), for both years. Tolerance: 2 units or 0.05% of the total.

### 5.3 Swings
Headline figures with a change of 25% or more, and shares in % that move 5 points or more.

### 5.4 Value chain screen
Partners sorted by share within each side. In scope if 2% or more. If those in scope cover more than 75%, disclosure stops at the partner that takes cumulative coverage to 75%.

### 5.5 Readiness rating
Red: a ratio finding or a total that does not add up. Amber: swings to explain or missing values. Green: none of these.

## 6. Results, FY2025-26

| KPI | Reported | Recomputed | Variance | Cause |
|---|---|---|---|---|
| Scope 1+2 per INR mn | 11.99 | 10.94 | +9.6% | 608,550 / 11.99 = 50,755, the FY2024-25 revenue |
| Scope 1+2 per US$ mn PPP | 0.59 | 222.48 | -99.7% | 11.99 / 0.59 = 20.3: factor divided |
| Scope 1+2 per MT | 1.06 | 1.13 | -6.0% | 608,550 / 1.06 = 574,104, close to the FY2024-25 output |
| Water per INR mn | 75.72 | 13.87 | +446.0% | 4,160,688 kL withdrawal / 75.72 = 54,948 |
| Water per US$ mn PPP | 3.72 | 282.07 | -98.7% | Withdrawal, and factor divided |
| Water per MT | 7.71 | 1.43 | +439.1% | Withdrawal used |
| Energy per INR mn | 126.34 | 124.79 | +1.2% | Matches (implied revenue INR 54,951 mn) |
| Energy per US$ mn PPP | 6.21 | 2,538.17 | -99.8% | Factor divided |
| Energy per MT | 12.87 | 12.87 | 0.0% | Matches (by construction, see section 4) |
| Waste per INR mn | 2.63 | 2.60 | +1.3% | Matches |
| Waste per US$ mn PPP | 0.13 | 52.82 | -99.8% | Factor divided |
| Waste per MT | 0.27 | 0.27 | +0.8% | Matches |

In FY2024-25, Scope 1+2 per INR mn (15.52) reproduces, which supports the reading that FY2025-26 reused last year's denominator. The FY2024-25 PPP ratios imply a factor of about 20.67, so the factor also changed between years.

Totals: 21 of 22 pass. B2 for FY2025-26: 125,529.65 recovered plus 19,083.54 disposed = 144,613.19 MT, which is 122.68 MT more than the 144,490.51 MT generated. This can happen when stored waste from an earlier year is sent out; it needs a note.

Swings: 12 headline figures. The largest are grid electricity +136.9%, fatalities -100% (1 to 0), Scope 2 +55.3%, other non-hazardous waste -51.6%, top 10 trading houses -43 points, Scope 1 -38.3% and fuel -37.0%.

Value chain (illustrative): suppliers 13 in scope covering 60.8%, cap does not bind; customers 17 in scope covering 82.6%, cap binds at 14 (76.3%).

Readiness: Red for GHG, water, energy and waste; Amber for wellbeing and safety, fairness, and openness; Green for gender diversity and inclusive development.

## 7. How it compares with other BRSR reviews

Three published reviews of BRSR filings, and the World Bank PPP series, show whether the issues found at Atul are unusual.

| Source | What it found | What it means here |
|---|---|---|
| KPMG India, Emerging trends in BRSR reporting (February 2026): 94 NIFTY100 companies, FY2024-25 | All had reasonable assurance on BRSR Core. 45 (47.9%) revised FY2023-24 comparatives; 22 (23.4%) left parts of the boundary out, 8 without a reason; one qualified opinion | Atul fits the pattern: base data assured, ratios that will need restating next year |
| IIM Bangalore (2026): 982 companies, FY2024-25 | Units and boundaries vary enough to create outliers. 49.08% cannot report water per unit of output, 47.15% energy, 51.02% waste | Atul reports per-tonne ratios but not the output behind them; the kit implies it (A2, A3) and flags it |
| Prayas Energy Group (November 2024): 190 companies, FY2023-24 | Units often unclear; some use rupees crore and others rupees as the denominator | The kit states every unit and rebuilds every denominator |
| World Bank, PPP conversion factor, GDP (PA.NUS.PPP, updated 13 July 2026) | India 20.09 for 2025 and 20.45 for 2024 | Atul implies 20.34 and 20.67, within 1.3%. The factor looks sourced; the direction is the error. At 20.09 the Scope 1+2 PPP ratio is 219.7, not 222.5, so the finding holds |

What this shows: the issues at Atul are the common ones, not one-offs. The reviews count problems across many filings. This kit goes a step further for one company: it rebuilds each ratio, names the likely cause and writes the question to send. The ISF note asks for the IMF factor; the World Bank series is a cross-check only.

## 8. Limits

- Findings are my reading of the published figures. The company may have reasons not shown in the report.
- The safety table on p133 extracts without clear row labels. I took row 1 as employees and row 2 as workers.
- I do not re-perform the underlying data. Atul's BRSR Core has reasonable assurance from DQS under ISAE 3000.
