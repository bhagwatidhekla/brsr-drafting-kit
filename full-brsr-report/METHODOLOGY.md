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
| Scope 2 | Grid MWh x CEA factor; green open access and captive solar at zero | GHG Protocol Scope 2 Guidance; CEA v21 and v22 |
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
- The FY2025-26 CEA factor (0.675) was read from secondary sources; confirm against the CEA v22.0 document.
- Scope 3 is a screening estimate with spend and activity factors (356,264 tCO2e). It is a leadership indicator, not BRSR Core.
- The company, people and data are fictional.

## 7. Standards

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
- CEA CO2 Baseline Database for the Indian Power Sector, v21.0 (FY2024-25 factor 0.710) and v22.0 (FY2025-26 factor 0.675, flagged as read from secondary sources)
- Green Energy Open Access Rules, Ministry of Power, 6 June 2022
