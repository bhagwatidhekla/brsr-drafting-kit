"""README.md, METHODOLOGY.md, outputs/findings.md, the methodology report and the deck for the
Trivenika full BRSR (fictional). All numbers come from brsr_full.run().
Run: python build_docs.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '_tools'))
import kit  # noqa: E402
import brsr_full as B  # noqa: E402

CY, PY_ = B.CY, B.PY_
R = B.run(write=True); m = R['_meta'].extra; X = B.load()
gh, en, wa, wsd, den, saf = m['gh'], m['en'], m['wa'], m['wsd'], m['den'], m['saf']
f0 = lambda v: f'{v:,.0f}'
grid = {fy: B.energy_table(X).query('fy == @fy and source_code == "grid"').quantity.sum() for fy in [CY, PY_]}
gf = {fy: float(X['fac'].at[f'GRID_{fy}', 'value']) for fy in [CY, PY_]}
s2_factor_effect = grid[CY] * (gf[CY] - gf[PY_])
s2_volume_effect = (grid[CY] - grid[PY_]) * gf[PY_]
GF_FIRST = 0.727  # CEA FY2023-24 factor, the latest published when the FY2024-25 BRSR was filed in mid-2025
restate = grid[PY_] * (GF_FIRST - gf[PY_])
tot_chg = (gh[CY]['total'] / gh[PY_]['total'] - 1) * 100
out_chg = (den[CY]['output_t'] / den[PY_]['output_t'] - 1) * 100
int_chg = (gh[CY]['int_per_t'] / gh[PY_]['int_per_t'] - 1) * 100
s1_chg = (gh[CY]['scope1'] / gh[PY_]['scope1'] - 1) * 100
a20 = R['A-20a'].df.set_index('Particulars')
people = int(a20.loc[['Total employees (D + E)', 'Total workers (F + G)'], 'Total (A)'].sum())
women = int(a20.loc[['Total employees (D + E)', 'Total workers (F + G)'], 'Female No. (C)'].sum())
ow = int(a20.at['Other than permanent (G)', 'Total (A)'])
wt = X['water']; s = wt[wt.fy == CY]; st = X['sites'][X['sites'].water_stressed == 'Yes'].site_id
stress_cons = s[(s.flow == 'withdrawal') & s.site_id.isin(st)].kl.sum() - s[(s.flow == 'discharge') & s.site_id.isin(st)].kl.sum()
stress_share = stress_cons / wa[CY]['consumption'] * 100
ng_share = B.energy_table(X).query('fy == @CY and source_code == "ng"').gj.sum() / en[CY]['total'] * 100
p5 = R['P3-E5'].df.set_index('Gender')
fem_ret_w = p5.at['Female', 'Permanent workers: retention rate (%)']
md3 = R['P5-E3a'].df.set_index('Category')
pay_ratio = md3.at['Employees other than BoD and KMP', 'Female median remuneration (Rs)'] / md3.at['Employees other than BoD and KMP', 'Male median remuneration (Rs)'] * 100
oa_pct = m['gh'][CY]['oa_loc'] / gh[CY]['total'] * 100
n_points = len(__import__('pandas').read_csv(os.path.join(HERE, 'outputs', 'data_points.csv')))
n_tables = len([k for k in R if k != '_meta'])
fat = saf[(CY, 'Workers')]['fatalities'] + saf[(CY, 'Employees')]['fatalities']

STANDARDS = [
    ('SEBI Master Circular for compliance with the LODR Regulations', '30 January 2026, Section IV-B: Annexure 16 (BRSR format), Annexure 17 (guidance), Annexure 17A (BRSR Core), para 2.4.2 (assurance glide path)'),
    ('SEBI circular SEBI/HO/CFD/CMD-2/P/CIR/2021/562', '10 May 2021: introduced the BRSR'),
    ('SEBI circular SEBI/HO/CFD/CFD-SEC-2/P/CIR/2023/122', '12 July 2023: BRSR Core and value chain disclosures'),
    ('SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177', '20 December 2024: ISF Industry Standards on BRSR Core'),
    ('SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2025/42', '28 March 2025: "assessment or assurance", voluntary value chain disclosure for the top 250 from FY2025-26, green credits indicator'),
    ('Industry Standards Forum, Industry Standards on Reporting of BRSR Core', 'applicable from FY2024-25: revenue from operations, PPP revenue, consumption-based water intensity, days payable formula'),
    ('National Guidelines on Responsible Business Conduct (NGRBC)', 'Ministry of Corporate Affairs, 2019'),
    ('GHG Protocol Corporate Standard', 'revised edition, 2004; Scope 2 Guidance, 2015; Scope 3 Standard, 2011'),
    ('IPCC 2006 Guidelines for National GHG Inventories, Vol 2', 'net calorific values and default emission factors'),
    ('IPCC Sixth Assessment Report (AR6), WG1', '2021: global warming potentials (CH4 27.9, N2O 273)'),
    ('CEA CO2 Baseline Database for the Indian Power Sector', 'v22.0, August 2026, Annexure-I weighted average including RE (FY2025-26 0.675; FY2024-25 0.710, restated from 0.727 used at first filing)'),
    ('Green Energy Open Access Rules', 'Ministry of Power, 6 June 2022'),
    ('ISAE 3000 (Revised) and ISAE 3410', 'IAASB assurance standards for the planned reasonable assurance on BRSR Core'),
    ('KPMG India, Emerging trends in BRSR reporting by listed companies', 'February 2026: NIFTY 100 benchmark on assurance, restatements and boundary'),
    ('Sansera Engineering Limited, BRSR FY2025-26', 'peer benchmark for safety and gender data'),
]

HEAD = [
    ('Scope 1 and 2 emissions', f'{f0(gh[CY]["total"])} tCO2e', f'{tot_chg:+.1f}% on {PY_}'),
    ('Scope 1 and 2 per tonne dispatched', f'{gh[CY]["int_per_t"]:.3f} tCO2e', f'{int_chg:+.1f}%'),
    ('Energy', f'{f0(en[CY]["total"])} GJ', f'{en[CY]["ren_share"]}% renewable'),
    ('Water consumption', f'{f0(wa[CY]["consumption"])} kL', f'{stress_share:.0f}% at two water-stressed sites'),
    ('Waste', f'{f0(wsd[CY]["total"])} t', f'{wsd[CY]["recovery_rate"]}% recovered'),
    ('People at 31 March 2026', f'{people:,}', f'{women / people * 100:.1f}% women; {ow:,} contract workers'),
    ('LTIFR, workers', f'{saf[(CY, "Workers")]["ltifr"]:.2f}', f'from {saf[(PY_, "Workers")]["ltifr"]:.2f}; {fat} fatality'),
    ('Wages paid to women', f'{m["gw"][CY]}% of total', f'from {m["gw"][PY_]}%'),
]

FINDINGS = [
    f'Emissions fell while output grew. Scope 1 and 2 fell {abs(tot_chg):.1f}% to {f0(gh[CY]["total"])} tCO2e while tonnes dispatched rose {out_chg:.1f}%, so intensity per tonne fell {abs(int_chg):.1f}% to {gh[CY]["int_per_t"]:.3f}.',
    f'About half the Scope 2 fall is the grid factor, not the company. Scope 2 fell {f0(gh[PY_]["scope2"] - gh[CY]["scope2"])} t. Lower grid use (more solar and open access) saved {f0(-s2_volume_effect)} t; the CEA factor dropping from {gf[PY_]} to {gf[CY]} saved {f0(-s2_factor_effect)} t. An assurer would ask for both effects to be shown.',
    f'Scope 1 rose {s1_chg:.1f}%. Natural gas is {ng_share:.0f}% of energy and grew with output. The furnace oil switch at Pithampur cut SOx from {m["airt"].at["SOx", PY_]:.1f} t to {m["airt"].at["SOx", CY]:.1f} t, but gas is still fossil. Renewable energy is only {en[CY]["ren_share"]}% of the total.',
    f'Green open access drives the result. It is counted at zero because the company holds the attributes. Counted on a location basis it would add {f0(gh[CY]["oa_loc"])} t, or {oa_pct:.1f}% of Scope 1 and 2. The note in P6 essential indicator 7 says so.',
    f'Safety is the hardest disclosure. Worker LTIFR fell from {saf[(PY_, "Workers")]["ltifr"]:.2f} to {saf[(CY, "Workers")]["ltifr"]:.2f}, but a contract worker died at Pithampur. Contract workers are {ow / people * 100:.0f}% of the workforce, so their safety data needs the same rigour as employees.',
    f'Gender numbers are low but moving. Women are {women / people * 100:.1f}% of people and earn {m["gw"][CY]}% of wages ({m["gw"][PY_]}% last year). The female median for employees is {pay_ratio:.0f}% of the male median. Retention after parental leave is only {fem_ret_w}% for female permanent workers.',
    f'Water risk sits at two plants. Sanand and Manesar are in water-stressed areas and use {stress_share:.0f}% of water consumed. Total consumption rose slightly to {f0(wa[CY]["consumption"])} kL while intensity per tonne fell to {wa[CY]["int_per_t"]:.2f} kL.',
    f'Value chain disclosure does not apply yet. The company ranks about 400 by market capitalisation, so BRSR Core needs assessment or assurance (top 500 from FY2025-26), but value chain disclosure is voluntary only for the top 250 (circular 2025/42).',
]

CHANGE = [
    f'The CEA grid factor. Each 0.01 change moves Scope 2 by {f0(grid[CY] * 0.01)} t.',
    f'The FY2024-25 comparative. Using the 0.727 factor from first filing instead of the restated 0.710 adds {f0(restate)} t to last year and turns the Scope 1 and 2 fall from {abs(tot_chg):.1f}% into {abs((gh[CY]["total"] / (gh[PY_]["total"] + restate) - 1) * 100):.1f}%.',
    'The PPP factor, an assumption until the IMF publishes it. Each 0.1 change moves PPP intensities by about 0.5%.',
    f'Treating green open access on a location basis adds {f0(gh[CY]["oa_loc"])} t.',
    'Reclassifying the Chakan, Sanand and Manesar towns would change the smaller towns wage share (BRSR Core attribute 7).',
]


def md_table(headers, rows):
    out = ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)]
    out += ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in rows]
    return '\n'.join(out)


# ------------------------------------------------------------------ findings.md
findings = f"""# Findings: Trivenika Auto Components Limited (fictional), BRSR FY2025-26

Fictional company. Every number is calculated from the dataset in `data/` by `brsr_full.py`.

## Headline results

{md_table(['Indicator', 'Value', 'Note'], HEAD)}

## What I found

""" + '\n'.join(f'{i}. {t}' for i, t in enumerate(FINDINGS, 1)) + """

## What would change the answer

""" + '\n'.join(f'- {t}' for t in CHANGE) + '\n'
open(os.path.join(HERE, 'outputs', 'findings.md'), 'w').write(findings)

# ------------------------------------------------------------------ README.md
readme = f"""# Full BRSR from raw data: Trivenika Auto Components Limited (fictional)

A complete Business Responsibility and Sustainability Report (BRSR) for FY2025-26, built from scratch. I made up an Indian auto components company, built its activity data, calculated every quantitative data point from that data, wrote every narrative answer, and produced a report ready to publish in the current SEBI format.

**Trivenika Auto Components Limited does not exist.** Every name, identifier and number is invented. This shows how a full BRSR is put together end to end, from plant meters and HR rosters to the filed document.

![Scope 1 and 2 emissions](outputs/fig1_ghg.png)

## The report

- **[Trivenika_BRSR_FY2025-26.pdf](report/Trivenika_BRSR_FY2025-26.pdf)** (and the editable [Word file](report/Trivenika_BRSR_FY2025-26.docx)): 41 pages. Section A (questions 1 to 26), Section B (questions 1 to 12), Section C (all nine principles, essential and leadership indicators), a BRSR Core summary and a calculation annexure.
- {n_tables} tables and {n_points:,} quantitative data points, all calculated from the dataset.

## Headline results, FY2025-26

{md_table(['Indicator', 'Value', 'Note'], HEAD)}

The full findings are in [outputs/findings.md](outputs/findings.md).

## What's inside

| File | What it is |
|---|---|
| `report/Trivenika_BRSR_FY2025-26.docx` and `.pdf` | The BRSR, in the Annexure 16 format |
| `report/Trivenika_BRSR_Methodology_Report.docx` and `.pdf` | How the report was built: scope, data, method, results, discussion |
| `report/Trivenika_BRSR_Deck.pptx` and `.pdf` | 13-slide deck |
| `model/Trivenika_BRSR_model.xlsx` | Excel model: 16 data sheets, a Calculations sheet with SUMIFS and COUNTIFS on the raw data, BRSR Core output, 88 checks against the Python engine (all pass), all {n_points:,} data points and a Data_Issues sheet |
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

""" + '\n'.join(f'- {a}, {b}' for a, b in STANDARDS) + """

## Note

This is an independent learning project by Bhagwati Sharan Dhekla. The company and all its data are fictional. It was not prepared with or for any company, and it has not been assured.
"""
open(os.path.join(HERE, 'README.md'), 'w').write(readme)

# ------------------------------------------------------------------ METHODOLOGY.md
meth = f"""# Methodology: full BRSR for Trivenika Auto Components Limited (fictional)

## 1. Scope

- Entity: Trivenika Auto Components Limited, a fictional listed maker of forged powertrain parts, transmission and axle assemblies, and aluminium die-cast EV housings.
- Boundary: standalone. Five plants (Chakan, Pithampur, Hosur, Sanand, Manesar) and the Pune office. The German subsidiary is outside the boundary.
- Period: 1 April 2025 to 31 March 2026, with FY2024-25 comparatives. Headcounts at 31 March.
- Size: revenue from operations Rs {den[CY]['revenue_cr']:,.2f} crore, about 400th by market capitalisation. That puts it in the top 500, so BRSR Core needs assessment or assurance in FY2025-26 (Master Circular para 2.4.2). Value chain disclosure does not apply (top 250 only, voluntary, circular 2025/42).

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

{md_table(['Indicator', 'Value', 'Note'], HEAD)}

All {n_points:,} data points are in `outputs/data_points.csv`. The BRSR Core values are in `outputs/brsr_core_kpis.csv`.

## 5. Checks

- The Excel model rebuilds every BRSR Core value and the year-end headcount with SUMIFS and COUNTIFS on the raw data. 88 of 88 checks agree with the Python engine to the precision disclosed.
- The report builder fails if a narrative placeholder is not filled. The PDF has no unfilled placeholders.
- Totals are checked in the engine: headcount by category equals the roster; waste routes equal waste generated; supplier and customer totals equal the financial lines.

## 6. Assumptions and gaps

- PPP factors are World Bank PA.NUS.PPP values (20.42 for 2024, 20.38 for 2025), labelled assumptions. The ISF standard asks for the latest IMF value; replace on filing.
- Both grid factors come from CEA v22.0 (August 2026), Annexure-I, weighted average including renewables: 0.675 for FY2025-26 and 0.710 for FY2024-25.
- Scope 3 is a screening estimate with spend and activity factors ({f0(m['s3tot'])} tCO2e). It is a leadership indicator, not BRSR Core.
- The company, people and data are fictional.

## 7. Comparatives, boundary and assurance

- **Restated comparative.** The FY2024-25 BRSR was filed in mid-2025, when the latest CEA factor was the FY2023-24 value (0.727). This report restates FY2024-25 Scope 2 with that year's own factor (0.710, CEA v22.0), which lowers the comparative by {f0(restate)} tCO2e. Real filers do this often: in KPMG's review of 94 NIFTY 100 BRSRs for FY2024-25, 45 revised their prior-year comparatives, and 5 gave no reason. This report gives the reason in the calculation annexure.
- **Boundary exclusion.** The German subsidiary is outside the standalone boundary. The reason is stated (a separate legal entity, consolidated only in the financial statements, and a sales and engineering support office whose sales are mostly resale of the company's own products, already counted here), because 8 of the 22 NIFTY 100 companies that excluded part of their boundary gave no reason.
- **Assurance plan.** As a top-500 company in FY2025-26 a real filer needs reasonable assurance or an assessment on BRSR Core (SEBI Master Circular, 30 January 2026, para 2.4.2). In FY2024-25 all 94 NIFTY 100 companies in KPMG's review chose reasonable assurance and none chose assessment. The plan here is reasonable assurance under ISAE 3000 (Revised) and ISAE 3410 on the nine Core attributes, with the evidence index in the Excel model's Calculations sheet as the starting file for the assurer.

## 8. Peer check

A real forging peer, Sansera Engineering, reports on a standalone basis in its FY2025-26 BRSR: worker LTIFR 0.145 (FY2024-25: 0.04), zero fatalities, women at 6.2% of employees and 9.3% of workers. Trivenika's worker LTIFR of {saf[(CY, "Workers")]["ltifr"]:.2f} and its fatality sit well above that peer, which is why the report gives the fatality its own root-cause note. Its share of women ({women / people * 100:.1f}%) is in the same range.

## 9. Standards

""" + '\n'.join(f'- {a}, {b}' for a, b in STANDARDS) + '\n'
open(os.path.join(HERE, 'METHODOLOGY.md'), 'w').write(meth)

# ------------------------------------------------------------------ methodology report
OUTR = os.path.join(HERE, 'report')
rp = kit.Report('Methodology report', 'Full BRSR from raw data', 'Trivenika Auto Components Limited (fictional), FY2025-26',
                ['Bhagwati Sharan Dhekla | Independent portfolio project | December 2026',
                 'Fictional company. All data generated for this project. Not prepared with or for any company. Not assured.'])
rp.h1('1. Summary')
rp.p(f'I built a complete BRSR for a fictional Indian auto components company, starting from raw activity data. The engine calculates {n_points:,} data points in {n_tables} tables, and the report follows the Annexure 16 format of the SEBI LODR Master Circular dated 30 January 2026. An Excel model rebuilds every BRSR Core value with live formulas and agrees with the Python engine on 88 of 88 checks.')
rp.table('Headline results, FY2025-26', ['Indicator', 'Value', 'Note'], HEAD, widths=[6, 4.5, 6])
rp.h1('2. Why build it this way')
rp.p('Most BRSR work starts from a client\'s spreadsheets. The hard part is turning registers and ledgers into the exact numbers the format asks for, and showing an assurer the trail. A fictional company let me build that trail end to end with no client data: every figure in the report traces back to a row in a data file, through one function in the engine.')
rp.h1('3. Scope and standards')
rp.bullets([('Entity:', 'standalone, five plants and the Pune office; the German subsidiary is outside the boundary.'),
            ('Period:', '1 April 2025 to 31 March 2026, with FY2024-25 comparatives.'),
            ('Assurance:', 'about 400th by market capitalisation, so BRSR Core needs assessment or assurance from FY2025-26 (top 500). Value chain disclosure is voluntary for the top 250 only, so it does not apply.')])
rp.table('Standards and circulars', ['Standard', 'Version and use'], STANDARDS, widths=[6.5, 10])
rp.h1('4. Data')
rp.p('gen_data.py writes 25 files with a fixed seed. The roster holds 13,327 people across three years, with join and exit dates, so headcount, turnover and leave data all come from the same records. A person-year file carries wages and benefit flags. Plant files hold meter readings, refrigerant top-ups, water flows, a waste register with 17 streams, and quarterly stack monitoring. The supplier master (960 suppliers) and customer ledger (235 customers) drive the openness and inclusive development indicators.')
rp.h1('5. Method')
rp.p('brsr_full.py has one block per BRSR question. Each block returns the table in the format\'s own layout, a calculation note and, where relevant, the BRSR Core attribute. narratives.py holds the written answers, with placeholders filled from the engine so text and tables cannot disagree. build_report.py assembles Sections A, B and C in order, adds a BRSR Core summary and an annexure with every calculation note and factor.')
rp.table('Key formulas', ['Item', 'Formula'], [
    ('Scope 1, fuels', 'TJ x (EF CO2 + EF CH4 x 27.9 + EF N2O x 273) / 1000 (IPCC 2006, AR6)'),
    ('Scope 2', 'Grid MWh x CEA factor; open access and solar at zero'),
    ('Water consumption', 'Withdrawal minus discharge (ISF)'),
    ('PPP intensity', 'Value / (revenue in Rs / PPP factor) (ISF)'),
    ('Days payable', 'Payables x 365 / cost of goods and services procured (ISF)'),
    ('LTIFR', '(LTIs + high-consequence injuries + fatalities) x 1,000,000 / hours')], widths=[4.5, 12])
rp.h1('6. Results')
for img, cap in [('fig1_ghg.png', 'Scope 1 and 2 emissions and intensity per tonne'), ('fig2_energy_mix.png', 'Energy by source, FY2025-26'),
                 ('fig3_workforce.png', 'People at 31 March 2026 by category and gender'), ('fig4_safety.png', 'LTIFR, employees and workers'),
                 ('fig5_waste.png', 'Waste by route, FY2025-26'), ('fig6_water.png', 'Water consumption by site, FY2025-26')]:
    rp.figure(os.path.join(HERE, 'outputs', img), cap, width_cm=14)
core = R['CORE'].df
rp.table('BRSR Core summary', ['Attr.', 'Parameter', CY, PY_],
         [(r[0], r[2], f'{r[3]:,}', f'{r[4]:,}') for r in core.itertuples(index=False)], widths=[1.3, 9.5, 2.8, 2.8], font=8.5)
rp.h1('7. Discussion')
rp.numbered(FINDINGS)
rp.h2('What would change the answer')
rp.bullets(CHANGE)
rp.h1('8. Next steps')
rp.bullets(['Replace the PPP and FY2025-26 grid factors with the official values before filing.',
            'Add a market-based Scope 2 view with renewable energy certificates alongside the location view.',
            'Draft the assurance file: one evidence pack per BRSR Core attribute, mapped to the engine functions.',
            'Extend to value chain disclosures once the company enters the top 250.'])
rp.h1('Annex: files')
rp.table('Repository files', ['File', 'Purpose'], [
    ('gen_data.py', 'Builds the dataset'), ('brsr_full.py', 'Calculates every data point'), ('narratives.py', 'Written answers'),
    ('build_report.py', 'Writes the BRSR'), ('build_model.py', 'Excel model and checks'), ('trivenika_brsr.ipynb', 'Notebook')], widths=[5, 11.5])
rp.save(os.path.join(OUTR, 'Trivenika_BRSR_Methodology_Report.docx'))

# ------------------------------------------------------------------ deck
D = kit.Deck('Full BRSR from raw data | Trivenika Auto Components (fictional) FY2025-26 | Independent portfolio project')
D.title_slide('Portfolio case study', 'A full BRSR, built from raw data', 'Trivenika Auto Components Limited (fictional), FY2025-26',
              'Bhagwati Sharan Dhekla | SEBI LODR Master Circular, 30 January 2026 (Annexures 16, 17, 17A)')
D.kpis('The output', 'A report ready to publish, every number traced to data',
       [(f'{n_points:,}', 'data points', f'{n_tables} tables, all calculated from the dataset'),
        ('41', 'pages', 'Sections A, B, C, BRSR Core summary and calculation annexure'),
        ('88 / 88', 'checks pass', 'Excel formulas agree with the Python engine')],
       [('Why fictional', 'No client data. Full control of the trail from register to report.'),
        ('Format', 'Annexure 16 to the Master Circular of 30 January 2026.'),
        ('Files', 'Word, PDF, Excel model, notebook and engine.')])
D.bullets('The company', 'An auto components maker, about 400th by market cap', [
    ('Products:', 'forged powertrain parts, transmission and axle assemblies, die-cast EV housings'),
    ('Sites:', 'five plants in five states and an office in Pune'),
    ('People:', f'{people:,} at 31 March 2026, {ow:,} of them contract workers'),
    ('Reporting:', 'top 500, so BRSR Core needs assessment or assurance; value chain disclosure does not apply')])
D.bullets('The data', '25 files, built the way a company records them', [
    ('Plants:', 'energy meters by source, refrigerant top-ups, water flows, 17 waste streams, stack monitoring'),
    ('People:', 'a roster of 13,327 people over three years, with wages, benefits, training and leave'),
    ('Registers:', 'safety incidents, complaints from every stakeholder group, CSR projects'),
    ('Ledgers:', '960 suppliers and 235 customers, tied to the financial lines')])
D.table('The method', 'One function per BRSR question', ['Step', 'What it does'], [
    ('gen_data.py', 'Builds the dataset with a fixed seed'), ('brsr_full.py', 'Calculates every table in the format\'s own layout'),
    ('narratives.py', 'Written answers, figures filled from the engine'), ('build_report.py', 'Assembles Sections A, B, C and the annexure'),
    ('build_model.py', 'Rebuilds BRSR Core in Excel and checks it')], col_w=[3.5, 8])
D.image('Result', f'Emissions fell {abs(tot_chg):.1f}% while output grew {out_chg:.1f}%', os.path.join(HERE, 'outputs', 'fig1_ghg.png'),
        side_points=[f'Intensity per tonne {gh[PY_]["int_per_t"]:.3f} to {gh[CY]["int_per_t"]:.3f}', f'Grid factor change explains {f0(-s2_factor_effect)} t of the Scope 2 fall', f'Scope 1 rose {s1_chg:.1f}% with gas use'])
D.image('Result', f'Energy is {ng_share:.0f}% natural gas; {en[CY]["ren_share"]}% renewable', os.path.join(HERE, 'outputs', 'fig2_energy_mix.png'),
        side_points=[f'Open access on a location basis would add {f0(gh[CY]["oa_loc"])} t', 'Furnace oil switch at Pithampur cut SOx', 'Gas is the next decarbonisation problem'])
D.image('Result', f'{people:,} people, {women / people * 100:.1f}% women', os.path.join(HERE, 'outputs', 'fig3_workforce.png'),
        side_points=[f'Women earn {m["gw"][CY]}% of wages', f'Female permanent worker retention after leave {fem_ret_w}%', f'{m["posh"][0][0]} POSH complaints, {m["posh"][0][2]} upheld'])
D.image('Result', 'Injury rates fell, but a contract worker died', os.path.join(HERE, 'outputs', 'fig4_safety.png'),
        side_points=[f'Worker LTIFR {saf[(PY_, "Workers")]["ltifr"]:.2f} to {saf[(CY, "Workers")]["ltifr"]:.2f}', 'Root cause analysis disclosed in P3 essential indicator 15', 'Contract worker data needs employee-level rigour'])
D.image('Result', f'{wsd[CY]["recovery_rate"]}% of waste recovered; water risk at two plants', os.path.join(HERE, 'outputs', 'fig6_water.png'),
        side_points=[f'Sanand and Manesar use {stress_share:.0f}% of water consumed', f'Water per tonne {wa[CY]["int_per_t"]:.2f} kL', 'Three plants run zero liquid discharge'])
D.table('BRSR Core', 'BRSR Core values, FY2025-26 against FY2024-25', ['Parameter', CY, PY_],
        [(r[2], f'{r[3]:,}', f'{r[4]:,}') for r in core.itertuples(index=False) if r[2] in (
            'Total Scope 1 emissions (tCO2e)', 'Total Scope 2 emissions (tCO2e)', 'Total water consumption (kL)', 'Total energy consumed (GJ)',
            'Total waste generated (t)', 'Gross wages paid to females as % of total wages', 'Input material from MSMEs / small producers (%)',
            'Number of days of accounts payable')], col_w=[7.5, 2.2, 2.2], size=11)
D.bullets('What would change the answer', 'Three numbers to confirm before filing', [('Grid factor:', f'each 0.01 change moves Scope 2 by {f0(grid[CY] * 0.01)} t'), ('PPP factor:', 'an assumption until the IMF publishes it; each 0.1 moves PPP intensities by about 0.5%'), ('Open access:', f'a location-based view adds {f0(gh[CY]["oa_loc"])} t')])
D.bullets('Next steps', 'From draft to filing', [('Factors:', 'replace PPP and grid factors with official values'),
                                                ('Scope 2:', 'add a market-based view'),
                                                ('Assurance:', 'one evidence pack per Core attribute, mapped to the engine'),
                                                ('Value chain:', 'extend when the company enters the top 250')])
D.save(os.path.join(OUTR, 'Trivenika_BRSR_Deck.pptx'))
print('docs ok')
