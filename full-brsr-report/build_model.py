"""Build model/Trivenika_BRSR_model.xlsx: raw data sheets plus live formulas for BRSR Core and the
headcount table, and a Checks sheet that compares every formula result with brsr_full.py.

Run:  python build_model.py
"""
import os, sys, datetime as dt
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import CellIsRule

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '_tools'))
import kit  # noqa: E402
import brsr_full as B  # noqa: E402

OUT = os.path.join(HERE, 'model', 'Trivenika_BRSR_model.xlsx')
CY, PY_ = B.CY, B.PY_
FYS = [CY, PY_]
S = kit.xl_styles()
INPUT_FONT = Font(color='0000FF')


def fac(k):
    return f'INDEX(Factors!$C:$C,MATCH("{k}",Factors!$A:$A,0))'


def data_sheet(wb, name, df, note, input_cols='all', widths=None, extra=None):
    """Write a DataFrame as a raw data sheet. Row 1 note, row 3 header, data from row 4.
    extra: list of (header, formula_template) with {r} for the row number."""
    ws = wb.create_sheet(name)
    ws['A1'] = note; ws['A1'].font = S['note']
    cols = list(df.columns) + [h for h, _ in (extra or [])]
    kit.xl_header(ws, 3, cols, widths)
    n0 = 4
    for i, row in enumerate(df.itertuples(index=False)):
        r = n0 + i
        vals = []
        for x in row:
            if isinstance(x, float) and pd.isna(x):
                vals.append(None)
            elif isinstance(x, pd.Timestamp):
                vals.append(None if pd.isna(x) else x.to_pydatetime().date())
            elif hasattr(x, 'item'):
                vals.append(x.item())
            else:
                vals.append(x)
        for h, tmpl in (extra or []):
            vals.append(tmpl.format(r=r))
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=j, value=v)
            if j <= len(df.columns) and input_cols == 'all':
                c.font = INPUT_FONT
            if isinstance(v, dt.date):
                c.number_format = 'yyyy-mm-dd'
    ws.freeze_panes = 'A4'
    last = n0 + len(df) - 1
    return ws, last


def col_of(df, name):
    return L(list(df.columns).index(name) + 1)


def build():
    X = B.load(); R = B.run(write=False)
    wb = Workbook(); cover = wb.active; cover.title = 'Cover'

    # ---------------------------------------------------------------- inputs
    fac_df = X['fac'].reset_index()[['factor_id', 'parameter', 'value', 'unit', 'source', 'status']]
    wsF, _ = data_sheet(wb, 'Factors', fac_df, 'Emission factors, conversion factors and assumptions. Blue cells are inputs. Change a value and every result updates.',
                        widths=[22, 44, 12, 16, 70, 18])
    fin_df = X['fin'].reset_index()
    wsFin, finlast = data_sheet(wb, 'Financials', fin_df, 'Financial lines, Rs crore. Source: data/financials.csv (fictional company).', widths=[70, 14, 14, 14])
    fin_rows = {item: 4 + i for i, item in enumerate(fin_df.line_item)}
    fcol = {fy: col_of(fin_df, fy) for fy in ['FY2023-24', PY_, CY]}

    def F(item, fy):
        return f'Financials!${fcol[fy]}${fin_rows[item]}'

    prod = X['prod']; wsP, plast = data_sheet(wb, 'Production', prod, 'Finished components dispatched, tonnes.', widths=[12, 10, 12])

    en = X['energy']
    gj = ('=IF(OR(C{r}="grid",C{r}="solar",C{r}="ppa"),G{r}*3.6,IF(C{r}="ng",G{r}*' + fac('MMBTU_GJ') + '*' + fac('NCV_NG_GCV') +
          ',IF(C{r}="diesel",G{r}*' + fac('DEN_DIESEL') + '*' + fac('NCV_DIESEL') + ',IF(C{r}="lpg",G{r}*' + fac('NCV_LPG') +
          ',IF(C{r}="fo",G{r}*' + fac('DEN_FO') + '*' + fac('NCV_FO') + ',NA())))))')
    co2e = ('=IF(E{r}="Fuel",I{r}/1000*(INDEX(Factors!$C:$C,MATCH("EF_CO2_"&UPPER(C{r}),Factors!$A:$A,0))'
            '+IF(OR(C{r}="ng",C{r}="lpg"),' + fac('EF_CH4_GAS') + ',' + fac('EF_CH4_OIL') + ')*' + fac('GWP_CH4') +
            '+IF(OR(C{r}="ng",C{r}="lpg"),' + fac('EF_N2O_GAS') + ',' + fac('EF_N2O_OIL') + ')*' + fac('GWP_N2O') + ')/1000,0)')
    wsE, elast = data_sheet(wb, 'Energy', en, 'Energy activity data. Columns I and J are formulas: GJ from IPCC 2006 NCVs, and Scope 1 tCO2e (CO2 + CH4 + N2O, AR6 GWPs) for fuels.',
                            widths=[12, 9, 10, 30, 12, 15, 12, 8, 14, 14], extra=[('gj', gj), ('scope1_tco2e', co2e)])
    refr = X['ref']
    wsR, rlast = data_sheet(wb, 'Refrigerants', refr, 'Refrigerant top-ups (kg). Column E: tCO2e with AR6 GWPs.', widths=[12, 9, 12, 12, 14],
                            extra=[('tco2e', '=D{r}/1000*IF(C{r}="R-410A",' + fac('GWP_R410A') + ',' + fac('GWP_R134A') + ')')])
    wat = X['water']; wsW, wlast = data_sheet(wb, 'Water', wat, 'Water withdrawal and discharge, kL.', widths=[12, 9, 12, 30, 12, 30])
    was = X['waste']; wsWa, walast = data_sheet(wb, 'Waste', was, 'Waste register, tonnes. Category letters follow the BRSR format (A plastic to H other).', widths=[12, 9, 50, 10, 24, 10])
    sites = X['sites']; wsS, slast = data_sheet(wb, 'Sites', sites, 'Sites and their location class (RBI population groups).', widths=[8, 18, 12, 12, 14, 10, 14, 34, 12])
    ros = X['roster'].copy()
    wsRo, rolast = data_sheet(wb, 'Roster', ros, 'Workforce roster FY2023-24 to FY2025-26 (fictional people). Headcount at a date = joined on or before it and not exited by it.',
                              widths=[10, 8, 24, 10, 18, 8, 10, 8, 8, 12, 12])
    pyc = ['fy', 'person_id', 'category', 'gender', 'site_id', 'is_kmp', 'annual_gross_wage_inr']
    pyr = X['py'][pyc]
    wsPy, pylast = data_sheet(wb, 'PersonYear', pyr, 'One row per person per year on the rolls at year end, with annualised gross wages (Rs).', widths=[12, 10, 8, 8, 8, 8, 16])
    hrs = X['hours']; wsH, hlast = data_sheet(wb, 'Hours', hrs, 'Person-hours worked, from time-office records and contractor muster rolls.', widths=[12, 9, 12, 14])
    inc = X['inc']; wsI, ilast = data_sheet(wb, 'Incidents', inc, 'Safety incident register.', widths=[10, 12, 9, 12, 20, 26, 10])
    cm = X['comp']; wsC, clast = data_sheet(wb, 'Complaints', cm, 'Grievance and complaint register (all stakeholder groups).', widths=[10, 12, 24, 36, 16, 8])
    sup = X['sup']; wsSu, sulast = data_sheet(wb, 'Suppliers', sup, 'Supplier master with spend (Rs). Input material = goods bought for production.',
                                               widths=[8, 26, 10, 8, 8, 12, 12, 10, 10, 10, 10, 10, 16, 16])
    cu = X['cust']; wsCu, culast = data_sheet(wb, 'Customers', cu, 'Customer sales ledger (Rs), sale of products.', widths=[26, 22, 10, 16, 16])
    wbd = X['wb'].reset_index(); wsWb, wblast = data_sheet(wb, 'Wellbeing', wbd, 'Spend on employee and worker well-being, Rs crore.', widths=[60, 14, 14])

    def rng(sheet, df, col, last):
        c = col_of(df, col); return f"{sheet}!${c}$4:${c}${last}"

    # ---------------------------------------------------------------- calculations
    ws = wb.create_sheet('Calculations', 1)
    ws['A1'] = 'Calculations (live formulas)'; ws['A1'].font = S['title']
    ws['A2'] = 'Every number here is a formula on the data sheets. Columns C and D are FY2025-26 and FY2024-25.'; ws['A2'].font = S['note']
    kit.xl_header(ws, 4, ['Key', 'Calculation', CY, PY_, 'Unit', 'How it is worked out'], [22, 58, 16, 16, 16, 80])
    REF = {}
    r = [5]

    def row(key, label, f_cy, f_py, unit, how, fmt='#,##0.00'):
        rr = r[0]
        ws.cell(row=rr, column=1, value=key); ws.cell(row=rr, column=2, value=label)
        for j, (fy, f) in enumerate([(CY, f_cy), (PY_, f_py)]):
            c = ws.cell(row=rr, column=3 + j, value=f); c.number_format = fmt
            REF[(key, fy)] = f'Calculations!${L(3 + j)}${rr}'
        ws.cell(row=rr, column=5, value=unit); ws.cell(row=rr, column=6, value=how).alignment = S['wrap']
        r[0] += 1

    def sec(t):
        r[0] += 1; c = ws.cell(row=r[0], column=1, value=t); c.font = S['bold']; c.fill = S['pale']; r[0] += 1

    def both(key, label, fn, unit, how, fmt='#,##0.00'):
        row(key, label, fn(CY), fn(PY_), unit, how, fmt)

    def ref(key, fy):
        return REF[(key, fy)]

    # denominators
    sec('Denominators (ISF Industry Standards)')
    both('rev_cr', 'Revenue from operations', lambda fy: f'={F("Revenue from operations", fy)}', 'Rs crore', 'Financials sheet')
    both('ppp', 'PPP conversion factor (assumption)', lambda fy: f'={fac("PPP_" + fy)}', 'Rs per international $', 'World Bank PA.NUS.PPP; replace with the IMF rate on filing', '0.00')
    both('rev_ppp', 'Revenue in US$ million PPP', lambda fy: f'={ref("rev_cr", fy)}*1E7/{ref("ppp", fy)}/1E6', 'US$ million PPP', 'Revenue in rupees divided by the PPP factor')
    pr = rng('Production', prod, 'fy', plast); pt = rng('Production', prod, 'output_t', plast)
    both('out_t', 'Finished components dispatched', lambda fy: f'=SUMIFS({pt},{pr},"{fy}")', 'tonnes', 'Production sheet', '#,##0')

    # energy
    sec('Attribute 3: energy')
    efy, ekind, eren, egj = (rng('Energy', en, 'fy', elast), rng('Energy', en, 'kind', elast), rng('Energy', en, 'renewable', elast), f'Energy!$I$4:$I${elast}')
    both('en_A', 'Renewable electricity (A)', lambda fy: f'=SUMIFS({egj},{efy},"{fy}",{ekind},"Electricity",{eren},"Renewable")', 'GJ', 'Rooftop solar and green open access', '#,##0')
    both('en_B', 'Renewable fuel (B)', lambda fy: f'=SUMIFS({egj},{efy},"{fy}",{ekind},"Fuel",{eren},"Renewable")', 'GJ', 'None in the data', '#,##0')
    both('en_D', 'Non-renewable electricity (D)', lambda fy: f'=SUMIFS({egj},{efy},"{fy}",{ekind},"Electricity",{eren},"Non-renewable")', 'GJ', 'Grid', '#,##0')
    both('en_E', 'Non-renewable fuel (E)', lambda fy: f'=SUMIFS({egj},{efy},"{fy}",{ekind},"Fuel",{eren},"Non-renewable")', 'GJ', 'Natural gas, diesel, LPG, furnace oil', '#,##0')
    both('en_tot', 'Total energy (A+B+D+E)', lambda fy: f'={ref("en_A", fy)}+{ref("en_B", fy)}+{ref("en_D", fy)}+{ref("en_E", fy)}', 'GJ', 'C and F are nil', '#,##0')
    both('en_ren', 'Renewable share', lambda fy: f'=({ref("en_A", fy)}+{ref("en_B", fy)})/{ref("en_tot", fy)}*100', '%', '', '0.0')
    both('en_int_cr', 'Energy intensity per Rs crore', lambda fy: f'={ref("en_tot", fy)}/{ref("rev_cr", fy)}', 'GJ per Rs crore', '', '0.0000')
    both('en_int_ppp', 'Energy intensity per US$ million PPP', lambda fy: f'={ref("en_tot", fy)}/{ref("rev_ppp", fy)}', 'GJ per US$ mn PPP', '', '0.0000')
    both('en_int_t', 'Energy intensity per tonne', lambda fy: f'={ref("en_tot", fy)}/{ref("out_t", fy)}', 'GJ per tonne', '', '0.0000')

    # GHG
    sec('Attribute 1: greenhouse gases')
    ecode = rng('Energy', en, 'source_code', elast); eq = rng('Energy', en, 'quantity', elast)
    rfy = rng('Refrigerants', refr, 'fy', rlast)
    both('s1_fuel', 'Scope 1 from fuels', lambda fy: f'=SUMIFS(Energy!$J$4:$J${elast},{efy},"{fy}")', 'tCO2e', 'IPCC 2006 emission factors, AR6 GWPs', '#,##0')
    both('s1_ref', 'Scope 1 from refrigerants', lambda fy: f'=SUMIFS(Refrigerants!$E$4:$E${rlast},{rfy},"{fy}")', 'tCO2e', 'Top-up mass x GWP', '#,##0')
    both('s1', 'Total Scope 1', lambda fy: f'={ref("s1_fuel", fy)}+{ref("s1_ref", fy)}', 'tCO2e', '', '#,##0')
    both('grid', 'Grid electricity', lambda fy: f'=SUMIFS({eq},{efy},"{fy}",{ecode},"grid")', 'MWh', '', '#,##0')
    both('s2', 'Total Scope 2', lambda fy: f'={ref("grid", fy)}*{fac("GRID_" + fy)}', 'tCO2e', 'Grid MWh x CEA grid factor; green open access counted at zero (attributes held)', '#,##0')
    both('ghg_int_cr', 'Scope 1+2 per Rs crore', lambda fy: f'=({ref("s1", fy)}+{ref("s2", fy)})/{ref("rev_cr", fy)}', 'tCO2e per Rs crore', '', '0.0000')
    both('ghg_int_ppp', 'Scope 1+2 per US$ million PPP', lambda fy: f'=({ref("s1", fy)}+{ref("s2", fy)})/{ref("rev_ppp", fy)}', 'tCO2e per US$ mn PPP', '', '0.0000')
    both('ghg_int_t', 'Scope 1+2 per tonne', lambda fy: f'=({ref("s1", fy)}+{ref("s2", fy)})/{ref("out_t", fy)}', 'tCO2e per tonne', '', '0.0000')

    # water
    sec('Attribute 2: water')
    wfy, wflow, wkl = rng('Water', wat, 'fy', wlast), rng('Water', wat, 'flow', wlast), rng('Water', wat, 'kl', wlast)
    both('w_wd', 'Water withdrawal', lambda fy: f'=SUMIFS({wkl},{wfy},"{fy}",{wflow},"withdrawal")', 'kL', '', '#,##0')
    both('w_dis', 'Water discharge', lambda fy: f'=SUMIFS({wkl},{wfy},"{fy}",{wflow},"discharge")', 'kL', 'All to third parties', '#,##0')
    both('w_cons', 'Water consumption', lambda fy: f'={ref("w_wd", fy)}-{ref("w_dis", fy)}', 'kL', 'Withdrawal minus discharge (ISF)', '#,##0')
    both('w_int_cr', 'Water intensity per Rs crore', lambda fy: f'={ref("w_cons", fy)}/{ref("rev_cr", fy)}', 'kL per Rs crore', 'Uses consumption (ISF)', '0.0000')
    both('w_int_ppp', 'Water intensity per US$ million PPP', lambda fy: f'={ref("w_cons", fy)}/{ref("rev_ppp", fy)}', 'kL per US$ mn PPP', '', '0.0000')
    both('w_int_t', 'Water intensity per tonne', lambda fy: f'={ref("w_cons", fy)}/{ref("out_t", fy)}', 'kL per tonne', '', '0.0000')

    # waste
    sec('Attribute 4: waste')
    xfy, xcat, xroute, xt = (rng('Waste', was, c, walast) for c in ['fy', 'brsr_category', 'route', 'tonnes'])
    both('wa_plastic', 'Plastic waste (A)', lambda fy: f'=SUMIFS({xt},{xfy},"{fy}",{xcat},"A")', 't', '', '#,##0.0')
    both('wa_tot', 'Total waste generated', lambda fy: f'=SUMIFS({xt},{xfy},"{fy}")', 't', '', '#,##0.0')
    both('wa_rec', 'Waste recovered', lambda fy: '=' + '+'.join(f'SUMIFS({xt},{xfy},"{fy}",{xroute},"{k}")' for k in ['Recycled', 'Reused', 'Other recovery operations']), 't', 'Recycled + re-used + other recovery', '#,##0.0')
    both('wa_dis', 'Waste disposed', lambda fy: '=' + '+'.join(f'SUMIFS({xt},{xfy},"{fy}",{xroute},"{k}")' for k in ['Incineration', 'Landfilling', 'Other disposal operations']), 't', 'Incineration + landfill + other disposal', '#,##0.0')
    both('wa_int_cr', 'Waste intensity per Rs crore', lambda fy: f'={ref("wa_tot", fy)}/{ref("rev_cr", fy)}', 't per Rs crore', '', '0.0000')
    both('wa_int_ppp', 'Waste intensity per US$ million PPP', lambda fy: f'={ref("wa_tot", fy)}/{ref("rev_ppp", fy)}', 't per US$ mn PPP', '', '0.0000')
    both('wa_int_t', 'Waste intensity per tonne', lambda fy: f'={ref("wa_tot", fy)}/{ref("out_t", fy)}', 't per tonne', '', '0.0000')

    # wellbeing and safety
    sec('Attribute 5: well-being and safety')
    wbc = {fy: col_of(wbd, fy) for fy in FYS}
    both('wb', 'Well-being spend as % of revenue', lambda fy: f'=SUM(Wellbeing!${wbc[fy]}$4:${wbc[fy]}${wblast})/{ref("rev_cr", fy)}*100', '%', 'Wellbeing sheet / revenue from operations', '0.00')
    ify, igrp, ityp = (rng('Incidents', inc, c, ilast) for c in ['fy', 'group', 'incident_type'])
    hfy, hgrp, hh = (rng('Hours', hrs, c, hlast) for c in ['fy', 'group', 'person_hours'])
    for g in ['Employees', 'Workers']:
        both(f'lti_{g}', f'Lost time injuries, {g.lower()}', lambda fy, g=g: '=' + '+'.join(f'COUNTIFS({ify},"{fy}",{igrp},"{g}",{ityp},"{t}")' for t in ['Lost time injury', 'High-consequence injury', 'Fatality']),
             'number', 'LTIs + high-consequence injuries + fatalities', '0')
        both(f'hrs_{g}', f'Person-hours, {g.lower()}', lambda fy, g=g: f'=SUMIFS({hh},{hfy},"{fy}",{hgrp},"{g}")', 'hours', '', '#,##0')
        both(f'ltifr_{g}', f'LTIFR, {g.lower()}', lambda fy, g=g: f'={ref(f"lti_{g}", fy)}*1E6/{ref(f"hrs_{g}", fy)}', 'per million hours', '', '0.00')
    both('fatal', 'Fatalities', lambda fy: f'=COUNTIFS({ify},"{fy}",{ityp},"Fatality")', 'number', '', '0')
    both('hci', 'High-consequence injuries (excluding fatalities)', lambda fy: f'=COUNTIFS({ify},"{fy}",{ityp},"High-consequence injury")', 'number', '', '0')

    # gender
    sec('Attribute 6: gender diversity')
    pfy, pg, pw, ps = (rng('PersonYear', pyr, c, pylast) for c in ['fy', 'gender', 'annual_gross_wage_inr', 'site_id'])
    both('gw', 'Gross wages paid to females, % of total', lambda fy: f'=SUMIFS({pw},{pfy},"{fy}",{pg},"Female")/SUMIFS({pw},{pfy},"{fy}")*100', '%', 'PersonYear sheet', '0.00')
    cfy, ctop, cup = (rng('Complaints', cm, c, clast) for c in ['fy', 'topic', 'upheld'])
    both('posh', 'POSH complaints', lambda fy: f'=COUNTIFS({cfy},"{fy}",{ctop},"Sexual harassment")', 'number', '', '0')
    both('posh_pct', 'POSH complaints as % of female staff', lambda fy: f'={ref("posh", fy)}/COUNTIFS({pfy},"{fy}",{pg},"Female")*100', '%', 'Female employees and workers on the rolls', '0.00')
    both('posh_up', 'POSH complaints upheld', lambda fy: f'=COUNTIFS({cfy},"{fy}",{ctop},"Sexual harassment",{cup},"Yes")', 'number', '', '0')

    # inclusive development
    sec('Attribute 7: inclusive development')
    sinp, smsme, sind, sth, srp = (rng('Suppliers', sup, c, sulast) for c in ['input_material', 'msme', 'in_india', 'trading_house', 'related_party'])
    sspend = {fy: rng('Suppliers', sup, f'spend_{fy}', sulast) for fy in FYS}
    both('msme', 'Input material from MSMEs', lambda fy: f'=SUMIFS({sspend[fy]},{sinp},"Yes",{smsme},"Yes")/SUMIFS({sspend[fy]},{sinp},"Yes")*100', '%', 'By value of input material', '0.0')
    both('india', 'Input material from within India', lambda fy: f'=SUMIFS({sspend[fy]},{sinp},"Yes",{sind},"Yes")/SUMIFS({sspend[fy]},{sinp},"Yes")*100', '%', '', '0.0')
    sid, scls = rng('Sites', sites, 'site_id', slast), rng('Sites', sites, 'location_class', slast)
    both('smalltown', 'Wages in rural and semi-urban locations', lambda fy: f'=SUMPRODUCT(SUMIFS({pw},{pfy},"{fy}",{ps},{sid})*(({scls}="Rural")+({scls}="Semi-urban")))/SUMIFS({pw},{pfy},"{fy}")*100',
         '%', 'Site wages summed by location class', '0.0')

    # customers and suppliers
    sec('Attribute 8 and 9: fairness and openness')
    both('dpo', 'Days of accounts payable', lambda fy: f'={F("Trade payables (closing)", fy)}*365/({F("Cost of materials consumed", fy)}+{F("Purchase of stock-in-trade", fy)}+{F("Other expenses (procured goods and services)", fy)})',
         'days', 'Closing trade payables x 365 / cost of goods and services procured (ISF)', '0.0')
    both('th', 'Purchases from trading houses', lambda fy: f'=SUMIFS({sspend[fy]},{sth},"Yes")/SUM({sspend[fy]})*100', '% of purchases', '', '0.00')
    ctype, crp = rng('Customers', cu, 'customer_type', culast), rng('Customers', cu, 'related_party', culast)
    csale = {fy: rng('Customers', cu, f'sales_{fy}', culast) for fy in FYS}
    both('dealers', 'Sales to dealers and distributors', lambda fy: f'=SUMIFS({csale[fy]},{ctype},"Dealer / distributor")/SUM({csale[fy]})*100', '% of sales', '', '0.00')
    both('rp_p', 'Purchases with related parties', lambda fy: f'=SUMIFS({sspend[fy]},{srp},"Yes")/SUM({sspend[fy]})*100', '% of purchases', '', '0.00')
    both('rp_s', 'Sales to related parties', lambda fy: f'=SUMIFS({csale[fy]},{crp},"Yes")/SUM({csale[fy]})*100', '% of sales', '', '0.00')

    # headcount
    sec('Section A, question 20a: headcount at year end (COUNTIFS on the roster)')
    rcat, rgen, rjoin, rexit = (rng('Roster', ros, c, rolast) for c in ['category', 'gender', 'join_date', 'exit_date'])
    ends = {CY: dt.date(2026, 3, 31), PY_: dt.date(2025, 3, 31)}
    hc_keys = []
    for cat, lab in [('PE', 'Permanent employees (D)'), ('OE', 'Other than permanent employees (E)'), ('PW', 'Permanent workers (F)'), ('OW', 'Other than permanent workers (G)')]:
        for g in ['Male', 'Female']:
            k = f'hc_{cat}_{g}'; hc_keys.append((k, cat, g, lab))
            both(k, f'{lab}, {g.lower()}', lambda fy, cat=cat, g=g:
                 f'=COUNTIFS({rcat},"{cat}",{rgen},"{g}",{rjoin},"<="&DATE({ends[fy].year},{ends[fy].month},{ends[fy].day}),{rexit},"")'
                 f'+COUNTIFS({rcat},"{cat}",{rgen},"{g}",{rjoin},"<="&DATE({ends[fy].year},{ends[fy].month},{ends[fy].day}),{rexit},">"&DATE({ends[fy].year},{ends[fy].month},{ends[fy].day}))',
                 'people', 'Joined on or before 31 March and not exited by then', '#,##0')
    ws.freeze_panes = 'C5'

    # ---------------------------------------------------------------- BRSR Core output and checks
    core = R['CORE'].df
    core_map = ['s1', 's2', 'ghg_int_cr', 'ghg_int_ppp', 'ghg_int_t', 'w_cons', 'w_int_cr', 'w_int_ppp', 'w_int_t', 'w_dis',
                'en_tot', 'en_ren', 'en_int_cr', 'en_int_ppp', 'en_int_t', 'wa_plastic', 'wa_tot', 'wa_int_cr', 'wa_int_ppp', 'wa_int_t', 'wa_rec', 'wa_dis',
                'wb', 'ltifr_Employees', 'ltifr_Workers', 'fatal', 'hci', 'gw', 'posh', 'posh_pct', 'posh_up', 'msme', 'india', 'smalltown',
                None, 'dpo', 'th', 'dealers', 'rp_p', 'rp_s']
    assert len(core_map) == len(core), (len(core_map), len(core))
    wo = wb.create_sheet('BRSR_Core', 2)
    wo['A1'] = 'BRSR Core (Annexure 17A, SEBI LODR Master Circular, 30 January 2026)'; wo['A1'].font = S['title']
    wo['A2'] = 'Linked to the Calculations sheet. Fictional company; not assured.'; wo['A2'].font = S['note']
    kit.xl_header(wo, 4, ['Attribute', 'Name', 'Parameter', CY, PY_], [10, 40, 62, 16, 16])
    chk = wb.create_sheet('Checks', 3)
    chk['A1'] = 'Checks: every formula result against the Python engine (brsr_full.py)'; chk['A1'].font = S['title']
    chk['A2'] = 'PASS when the Excel result rounds to the value the engine discloses (tolerance = half a unit in the last decimal place shown).'; chk['A2'].font = S['note']
    kit.xl_header(chk, 4, ['Item', 'Year', 'Excel model', 'Python engine', 'Difference', 'Tolerance', 'Result'], [62, 12, 16, 16, 14, 12, 10])
    cr = 5

    def add_check(label, fy, xl_ref, pyval, fmt):
        nonlocal cr
        chk.cell(row=cr, column=1, value=label); chk.cell(row=cr, column=2, value=fy)
        chk.cell(row=cr, column=3, value=f'={xl_ref}').number_format = fmt
        chk.cell(row=cr, column=4, value=float(pyval)).number_format = fmt
        chk.cell(row=cr, column=5, value=f'=C{cr}-D{cr}').number_format = '0.0000'
        txt = repr(round(float(pyval), 4)); dpl = len(txt.split('.')[1].rstrip('0')) if '.' in txt else 0
        chk.cell(row=cr, column=6, value=0.5 * 10 ** (-dpl) + 1e-9).number_format = '0.00000'
        chk.cell(row=cr, column=7, value=f'=IF(ABS(E{cr})<=F{cr},"PASS","CHECK")')
        cr += 1

    for i, (rowv, key) in enumerate(zip(core.itertuples(index=False), core_map)):
        rr = 5 + i
        wo.cell(row=rr, column=1, value=rowv[0]); wo.cell(row=rr, column=2, value=rowv[1]); wo.cell(row=rr, column=3, value=rowv[2])
        fmt = '#,##0' if abs(float(rowv[3])) >= 1000 else '0.0000' if abs(float(rowv[3])) < 10 else '#,##0.0'
        for j, fy in enumerate(FYS):
            c = wo.cell(row=rr, column=4 + j)
            if key is None:
                c.value = 0; c.font = INPUT_FONT
            else:
                c.value = f'={REF[(key, fy)]}'
            c.number_format = fmt
            add_check(f'BRSR Core: {rowv[2]}', fy, f'BRSR_Core!{L(4 + j)}{rr}', rowv[3 + j], fmt)
    # headcount checks
    a20 = R['A-20a'].df.set_index('Particulars')
    labmap = {'PE': 'Permanent (D)', 'OE': 'Other than permanent (E)', 'PW': 'Permanent (F)', 'OW': 'Other than permanent (G)'}
    for k, cat, g, lab in hc_keys:
        pv = a20.at[labmap[cat], 'Male No. (B)' if g == 'Male' else 'Female No. (C)']
        add_check(f'Headcount 31 March 2026: {lab}, {g.lower()}', CY, REF[(k, CY)], pv, '#,##0')
    last_chk = cr - 1
    chk.conditional_formatting.add(f'G5:G{last_chk}', CellIsRule(operator='equal', formula=['"PASS"'], fill=S['pass']))
    chk.conditional_formatting.add(f'G5:G{last_chk}', CellIsRule(operator='equal', formula=['"CHECK"'], fill=S['fail']))
    chk.cell(row=cr + 1, column=1, value='Checks passed').font = S['bold']
    chk.cell(row=cr + 1, column=3, value=f'=COUNTIF(G5:G{last_chk},"PASS")&" of "&COUNTA(G5:G{last_chk})')

    # ---------------------------------------------------------------- all data points, data issues, cover
    dpx = pd.read_csv(os.path.join(HERE, 'outputs', 'data_points.csv'))
    wsd, _ = data_sheet(wb, 'All_Data_Points', dpx, 'All 1,277 quantitative data points as written by brsr_full.py (values, not formulas). The BRSR_Core and Calculations sheets rebuild the key ones with formulas.',
                        input_cols=None, widths=[10, 50, 40, 40, 16, 16])
    iss = wb.create_sheet('Data_Issues')
    iss['A1'] = 'Data issues and assumptions'; iss['A1'].font = S['title']
    kit.xl_header(iss, 3, ['No.', 'Issue', 'Treatment', 'Effect on results'], [6, 50, 70, 50])
    issues = [
        ('PPP conversion factor for FY2025-26 not yet published by the IMF', 'World Bank PA.NUS.PPP for calendar 2025 (20.38) used and labelled an assumption', 'PPP intensities move about 0.2% per 0.05 change in the factor'),
        ('CEA grid factor v22.0 (FY2025-26) read from secondary sources', '0.675 tCO2/MWh used and flagged; confirm against the CEA PDF before filing', 'Scope 2 moves 1% per 0.0068 change in the factor'),
        ('Green open access power', 'Counted at zero emissions because the company holds the attributes (Green Energy Open Access Rules 2022)', 'A location-based view adds about 10,462 tCO2e in FY2025-26'),
        ('Format asks for intensity per rupee of turnover', 'Shown per Rs crore for readability; per rupee = per crore divided by 10 million', 'None'),
        ('Scope 3 is a screening estimate', 'Spend and activity based, with assumed factors; not part of BRSR Core', 'Order of magnitude only'),
        ('Fictional company', 'All data generated by gen_data.py with a fixed seed (2026)', 'Results are illustrative'),
    ]
    for i, (a, b_, c_) in enumerate(issues, 1):
        for j, v in enumerate([i, a, b_, c_], 1):
            iss.cell(row=3 + i, column=j, value=v).alignment = S['wrap']

    cover['A1'] = 'Trivenika Auto Components Limited (fictional): BRSR model FY2025-26'; cover['A1'].font = S['title']
    lines = [
        'Fictional company built for an independent portfolio project by Bhagwati Sharan Dhekla. Not a real filing.',
        'Format: SEBI LODR Master Circular dated 30 January 2026, Section IV-B, Annexures 16, 17 and 17A. Intensities follow the ISF Industry Standards on BRSR Core.',
        '',
        'How the workbook works',
        'Blue cells are inputs (raw data and factors). Black cells are formulas.',
        'Calculations: every BRSR Core value and the year-end headcount, worked out with SUMIFS and COUNTIFS on the data sheets.',
        'BRSR_Core: the nine Core attributes, linked to Calculations.',
        'Checks: each formula result against the Python engine (brsr_full.py). All should read PASS.',
        'All_Data_Points: the full 1,277 data points from the engine, for reference.',
        'Data sheets: Factors, Financials, Production, Energy, Refrigerants, Water, Waste, Sites, Roster, PersonYear, Hours, Incidents, Complaints, Suppliers, Customers, Wellbeing.',
        'Data_Issues: assumptions and gaps, and what they change.',
    ]
    for i, t in enumerate(lines, 3):
        c = cover.cell(row=i, column=1, value=t)
        if t == 'How the workbook works':
            c.font = S['bold']
    cover.column_dimensions['A'].width = 140

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    wbv, errs = kit.recalc_check(OUT, keep=True)
    res = [c.value for c in wbv['Checks']['G'][4:last_chk]]
    print('errors:', errs[:10], 'checks:', res.count('PASS'), 'of', len(res))
    bad = [(wbv['Checks'][f'A{i}'].value, wbv['Checks'][f'B{i}'].value, wbv['Checks'][f'C{i}'].value, wbv['Checks'][f'D{i}'].value)
           for i in range(5, last_chk + 1) if wbv['Checks'][f'G{i}'].value != 'PASS']
    for b_ in bad:
        print('  ', b_)
    return OUT


if __name__ == '__main__':
    build()
