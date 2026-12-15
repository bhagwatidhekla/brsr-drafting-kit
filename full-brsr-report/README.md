# Full BRSR from raw data: Trivenika Auto Components Limited (fictional)

A complete Business Responsibility and Sustainability Report (BRSR) for FY2025-26, built from scratch. I made up an Indian auto components company, built its activity data, calculated every quantitative data point from that data, wrote every narrative answer, and produced a report ready to publish in the current SEBI format.

**Trivenika Auto Components Limited does not exist.** Every name, identifier and number is invented. This shows how a full BRSR is put together end to end, from plant meters and HR rosters to the filed document.

![Scope 1 and 2 emissions](outputs/fig1_ghg.png)

## The report

- **[Trivenika_BRSR_FY2025-26.pdf](report/Trivenika_BRSR_FY2025-26.pdf)** (and the editable [Word file](report/Trivenika_BRSR_FY2025-26.docx)): 41 pages. Section A (questions 1 to 26), Section B (questions 1 to 12), Section C (all nine principles, essential and leadership indicators), a BRSR Core summary and a calculation annexure.
- 56 tables and 1,277 quantitative data points, all calculated from the dataset.

## Headline results, FY2025-26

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

The full findings are in [outputs/findings.md](outputs/findings.md).

## What's inside

| File | What it is |
|---|---|
| `report/Trivenika_BRSR_FY2025-26.docx` and `.pdf` | The BRSR, in the Annexure 16 format |
| `report/Trivenika_BRSR_Methodology_Report.docx` and `.pdf` | How the report was built: scope, data, method, results, discussion |
| `report/Trivenika_BRSR_Deck.pptx` and `.pdf` | 13-slide deck |
| `model/Trivenika_BRSR_model.xlsx` | Excel model: 16 data sheets, a Calculations sheet with SUMIFS and COUNTIFS on the raw data, BRSR Core output, 88 checks against the Python engine (all pass), all 1,277 data points and a Data_Issues sheet |
| `trivenika_brsr.ipynb` | The notebook: runs the engine, shows the key tables and checks the Excel model |
| `gen_data.py` | Builds the 25 data files with a fixed seed: 5 plants, 13,327 people over three years, 960 suppliers, 235 customers, energy, water, waste, air, safety and complaints registers |
| `brsr_full.py` | The calculation engine: one function per BRSR question |
| `narratives.py` | The written answers, with placeholders filled from the engine |
| `build_report.py` | Writes the BRSR in Word and PDF |
| `data/` | The dataset, `factors.csv` (every factor with its source) and `company_profile.csv` |
| `outputs/` | `data_points.csv`, `brsr_core_kpis.csv`, `scope3_screening.csv`, charts and `findings.md` |
| `METHODOLOGY.md` | Every number explained, standards cited |

## How to run

```bash
pip install -r ../requirements.txt
python gen_data.py        # rebuild the dataset (same seed, same numbers)
python brsr_full.py       # calculate all data points
python build_report.py    # write the BRSR (needs LibreOffice for the PDF)
python build_model.py     # build and check the Excel model
```

Or open the Excel model and change a blue input cell. The Calculations, BRSR_Core and Checks sheets update.

## Standards used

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

## Note

This is an independent learning project by Bhagwati Sharan Dhekla. The company and all its data are fictional. It was not prepared with or for any company, and it has not been assured.
