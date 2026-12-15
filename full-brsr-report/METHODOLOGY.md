# Methodology: full BRSR for Trivenika Auto Components Limited (fictional)

## 1. Scope

- Entity: Trivenika Auto Components Limited, a fictional listed maker of forged powertrain parts, transmission and axle assemblies, and aluminium die-cast EV housings.
- Boundary: standalone. Five plants (Chakan, Pithampur, Hosur, Sanand, Manesar) and the Pune office. The German subsidiary is outside the boundary.
- Period: 1 April 2025 to 31 March 2026, with FY2024-25 comparatives. Headcounts at 31 March.
- Size: revenue from operations Rs 3,246.81 crore, about 400th by market capitalisation. That puts it in the top 500, so BRSR Core needs assessment or assurance in FY2025-26 (Master Circular para 2.4.2). Value chain disclosure does not apply (top 250 only, voluntary, circular 2025/42).

## 2. Data

`gen_data.py` writes 25 files with a fixed random seed (2026). The design rules:

- Activity data is kept at the level a company records it: meter readings per source per plant, a person-level roster with join and exit dates, a person-year wage file, an incident register, a complaints register, a supplier master with spend, a customer sales ledger.
- Year-end headcounts hit set targets exactly, so the roster and the totals agree.
- Recovered plus disposed waste equals generated waste for every stream.
- Financial lines are consistent: the sales ledger equals sale of products, which is less than revenue from operations (scrap and export incentives sit in the gap).

## 3. Key formulas

| Item | Formula | Source |
|---|---|---|
| Energy from fuels (GJ) | Quantity x density x NCV (diesel, furnace oil); MMBTU x 1.055 x 0.90 (natural gas, GCV to NCV) | IPCC 2006 Vol 2 Ch 1 |
| Energy from electricity (GJ) | MWh x 3.6 | Unit conversion |
| Scope 1, fuels | TJ x (EF CO2 + EF CH4 x 27.9 + EF N2O x 273) / 1000 | IPCC 2006 Vol 2 Ch 2; AR6 GWPs |
| Scope 1, refrigerants | Top-up kg / 1000 x GWP (R-410A 2,256; HFC-134a 1,530) | AR6 |
| Scope 2 | Grid MWh x CEA factor; green open access and captive solar at zero | GHG Protocol Scope 2 Guidance; CEA v22.0 |
| Water consumption | Withdrawal minus discharge | ISF Industry Standards |
| Intensity per revenue | Value / revenue from operations (shown per Rs crore) | ISF Industry Standards |
| Intensity per PPP revenue | Value / (revenue in Rs / PPP factor) | ISF Industry Standards |
| Days payable | Closing trade payables x 365 / (materials + stock-in-trade + procured services) | ISF Industry Standards |
| LTIFR | (LTIs + high-consequence injuries + fatalities) x 1,000,000 / person-hours | Annexure 17 guidance |
| Turnover rate | Leavers / average of opening and closing headcount x 100 | Annexure 17 guidance |
| Wages to women | Female gross wages / total gross wages, all people on the rolls | BRSR Core attribute 6 |
| Smaller towns | Wages at rural and semi-urban sites / total wages; RBI population groups | BRSR Core attribute 7 |
| CSR obligation | 2% of average section 198 profit for the three previous years | Companies Act 2013, s.135 |

## 4. Results

| Indicator | Value | Note |
|---|---|---|
| Scope 1 and 2 emissions | 120,663 tCO2e | -2.9% on FY2024-25 |
| Scope 1 and 2 per tonne dispatched | 0.850 tCO2e | -10.4% |
| Energy | 1,375,788 GJ | 6.6% renewable |
| Water consumption | 447,800 kL | 22% at two water-stressed sites |
| Waste | 32,513 t | 95.5% recovered |
| People at 31 March 2026 | 8,117 | 10.8% women; 3,920 contract workers |
| LTIFR, workers | 0.58 | from 0.81; 1 fatality |
| Wages paid to women | 11.3% of total | from 10.3% |

All 1,277 data points are in `outputs/data_points.csv`. The BRSR Core values are in `outputs/brsr_core_kpis.csv`.

## 5. Checks

- The Excel model rebuilds every BRSR Core value and the year-end headcount with SUMIFS and COUNTIFS on the raw data. 88 of 88 checks agree with the Python engine to the precision disclosed.
- The report builder fails if a narrative placeholder is not filled. The PDF has no unfilled placeholders.
- Totals are checked in the engine: headcount by category equals the roster; waste routes equal waste generated; supplier and customer totals equal the financial lines.

## 6. Assumptions and gaps

- PPP factors are World Bank PA.NUS.PPP values (20.42 for 2024, 20.38 for 2025), labelled assumptions. The ISF standard asks for the latest IMF value; replace on filing.
- Both grid factors come from CEA v22.0 (August 2026), Annexure-I, weighted average including renewables: 0.675 for FY2025-26 and 0.710 for FY2024-25.
- Scope 3 is a screening estimate with spend and activity factors (356,264 tCO2e). It is a leadership indicator, not BRSR Core.
- The company, people and data are fictional.

## 7. Comparatives, boundary and assurance

- **Restated comparative.** The FY2024-25 BRSR was filed in mid-2025, when the latest CEA factor was the FY2023-24 value (0.727). This report restates FY2024-25 Scope 2 with that year's own factor (0.710, CEA v22.0), which lowers the comparative by 1,792 tCO2e. Real filers do this often: in KPMG's review of 94 NIFTY 100 BRSRs for FY2024-25, 45 revised their prior-year comparatives, and 5 gave no reason. This report gives the reason in the calculation annexure.
- **Boundary exclusion.** The German subsidiary is outside the standalone boundary. The reason is stated (a separate legal entity, consolidated only in the financial statements, and a sales and engineering support office whose sales are mostly resale of the company's own products, already counted here), because 8 of the 22 NIFTY 100 companies that excluded part of their boundary gave no reason.
- **Assurance plan.** As a top-500 company in FY2025-26 a real filer needs reasonable assurance or an assessment on BRSR Core (SEBI Master Circular, 30 January 2026, para 2.4.2). In FY2024-25 all 94 NIFTY 100 companies in KPMG's review chose reasonable assurance and none chose assessment. The plan here is reasonable assurance under ISAE 3000 (Revised) and ISAE 3410 on the nine Core attributes, with the evidence index in the Excel model's Calculations sheet as the starting file for the assurer.

## 8. Peer check

A real forging peer, Sansera Engineering, reports on a standalone basis in its FY2025-26 BRSR: worker LTIFR 0.145 (FY2024-25: 0.04), zero fatalities, women at 6.2% of employees and 9.3% of workers. Trivenika's worker LTIFR of 0.58 and its fatality sit well above that peer, which is why the report gives the fatality its own root-cause note. Its share of women (10.8%) is in the same range.

## 9. Standards

- SEBI Master Circular for compliance with the LODR Regulations, 30 January 2026, Section IV-B: Annexure 16 (BRSR format), Annexure 17 (guidance), Annexure 17A (BRSR Core), para 2.4.2 (assurance glide path)
- SEBI circular SEBI/HO/CFD/CMD-2/P/CIR/2021/562, 10 May 2021: introduced the BRSR
- SEBI circular SEBI/HO/CFD/CFD-SEC-2/P/CIR/2023/122, 12 July 2023: BRSR Core and value chain disclosures
- SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177, 20 December 2024: ISF Industry Standards on BRSR Core
- SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2025/42, 28 March 2025: "assessment or assurance", voluntary value chain disclosure for the top 250 from FY2025-26, green credits indicator
- Industry Standards Forum, Industry Standards on Reporting of BRSR Core, applicable from FY2024-25: revenue from operations, PPP revenue, consumption-based water intensity, days payable formula
- National Guidelines on Responsible Business Conduct (NGRBC), Ministry of Corporate Affairs, 2019
- GHG Protocol Corporate Standard, revised edition, 2004; Scope 2 Guidance, 2015; Scope 3 Standard, 2011
- IPCC 2006 Guidelines for National GHG Inventories, Vol 2, net calorific values and default emission factors
- IPCC Sixth Assessment Report (AR6), WG1, 2021: global warming potentials (CH4 27.9, N2O 273)
- CEA CO2 Baseline Database for the Indian Power Sector, v22.0, August 2026, Annexure-I weighted average including RE (FY2025-26 0.675; FY2024-25 0.710, restated from 0.727 used at first filing)
- Green Energy Open Access Rules, Ministry of Power, 6 June 2022
- ISAE 3000 (Revised) and ISAE 3410, IAASB assurance standards for the planned reasonable assurance on BRSR Core
- KPMG India, Emerging trends in BRSR reporting by listed companies, February 2026: NIFTY 100 benchmark on assurance, restatements and boundary
- Sansera Engineering Limited, BRSR FY2025-26, peer benchmark for safety and gender data
