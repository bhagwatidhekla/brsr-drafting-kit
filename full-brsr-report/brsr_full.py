"""Calculate every quantitative BRSR data point for Trivenika Auto Components Ltd (fictional).

Format: SEBI LODR Master Circular dated 30 January 2026, Section IV-B, Annexure 16 (BRSR),
Annexure 17 (guidance) and Annexure 17A (BRSR Core), which consolidate circulars
SEBI/HO/CFD/CMD-2/P/CIR/2021/562 (10 May 2021), SEBI/HO/CFD/CFD-SEC-2/P/CIR/2023/122 (12 July 2023),
SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177 (20 December 2024) and SEBI/HO/CFD/CFD-PoD-1/P/CIR/2025/42 (28 March 2025).
Intensity rules follow the ISF Industry Standards Note on BRSR Core (FY2024-25 onwards).

Usage:
    import brsr_full as B
    R = B.run()            # dict of question id -> Result
    R['P6-E7'].df          # a table as a DataFrame
"""
import os
from collections import OrderedDict
from dataclasses import dataclass, field
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'outputs')
CY, PY_ = 'FY2025-26', 'FY2024-25'
YEARS = [CY, PY_]
FY_START = {'FY2023-24': '2023-04-01', 'FY2024-25': '2024-04-01', 'FY2025-26': '2025-04-01'}
FY_END = {'FY2022-23': '2023-03-31', 'FY2023-24': '2024-03-31', 'FY2024-25': '2025-03-31', 'FY2025-26': '2026-03-31'}


@dataclass
class Result:
    qid: str
    title: str
    df: pd.DataFrame = None
    note: str = ''
    core: str = ''          # BRSR Core attribute number, if any
    extra: dict = field(default_factory=dict)


def load():
    r = lambda f, **k: pd.read_csv(os.path.join(D, f), **k)
    X = dict(
        sites=r('sites.csv'), prod=r('production.csv'), energy=r('energy_activity.csv'), ref=r('refrigerants.csv'),
        water=r('water.csv'), waste=r('waste_streams.csv'), air=r('stack_monitoring.csv'),
        roster=r('workforce_roster.csv', parse_dates=['join_date', 'exit_date']), py=r('workforce_person_year.csv'),
        board=r('board.csv'), kmp=r('kmp.csv'), hours=r('hours_worked.csv'), inc=r('safety_incidents.csv'),
        comp=r('complaints_register.csv'), sup=r('suppliers.csv'), cust=r('customers.csv'),
        fin=r('financials.csv').set_index('line_item'), wb=r('wellbeing_costs.csv').set_index('item'),
        prodl=r('product_lines.csv'), csr=r('csr_projects.csv'), ptrain=r('principle_training.csv'),
        s3=r('scope3_activity.csv'), fac=r('factors.csv').set_index('factor_id'),
        profile=r('company_profile.csv').set_index('field').value,
    )
    return X


def F(X, k):
    return float(X['fac'].at[k, 'value'])


def pct(a, b, dp=2):
    return round(100 * a / b, dp) if b else 0.0


def fin(X, item, fy):
    return float(X['fin'].at[item, fy])


# ---------------------------------------------------------------- common denominators
def denominators(X):
    out = {}
    for fy in YEARS:
        rev_cr = fin(X, 'Revenue from operations', fy)
        out[fy] = dict(
            revenue_cr=rev_cr,
            revenue_inr=rev_cr * 1e7,
            ppp=F(X, f'PPP_{fy}'),
            revenue_usd_ppp_mn=rev_cr * 1e7 / F(X, f'PPP_{fy}') / 1e6,
            output_t=float(X['prod'][X['prod'].fy == fy].output_t.sum()),
        )
    return out


def intensities(total, den, dp=4):
    """Per rupee (as the format asks), per Rs crore, per US$ mn PPP, per tonne of output."""
    return dict(per_rupee=total / den['revenue_inr'], per_crore=round(total / den['revenue_cr'], dp),
                per_usd_ppp_mn=round(total / den['revenue_usd_ppp_mn'], dp), per_t=round(total / den['output_t'], dp))


# ---------------------------------------------------------------- workforce helpers
def on_roll(X, date):
    r = X['roster']; d = pd.Timestamp(date)
    return r[(r.join_date <= d) & (r.exit_date.isna() | (r.exit_date > d))]


def leavers(X, fy):
    r = X['roster']; s = pd.Timestamp(FY_START[fy]); e = pd.Timestamp(FY_END[fy])
    return r[(r.exit_date >= s) & (r.exit_date <= e)]


def gsplit(df, col=None):
    """Male, Female, Total counts (or sums of col)."""
    if col is None:
        m = int((df.gender == 'Male').sum()); f = int((df.gender == 'Female').sum())
    else:
        m = df.loc[df.gender == 'Male', col].sum(); f = df.loc[df.gender == 'Female', col].sum()
    return m, f, m + f


def yes(s):
    return (s == 'Yes')


# ---------------------------------------------------------------- energy and emissions
def fuel_gj(X, row):
    q, c = row.quantity, row.source_code
    if c in ('grid', 'solar', 'ppa'):
        return q * 3.6
    if c == 'ng':
        return q * F(X, 'MMBTU_GJ') * F(X, 'NCV_NG_GCV')
    if c == 'diesel':
        return q * F(X, 'DEN_DIESEL') * F(X, 'NCV_DIESEL')
    if c == 'lpg':
        return q * F(X, 'NCV_LPG')
    if c == 'fo':
        return q * F(X, 'DEN_FO') * F(X, 'NCV_FO')
    raise ValueError(c)


def fuel_tco2e(X, code, gj):
    tj = gj / 1000
    co2 = {'ng': 'EF_CO2_NG', 'diesel': 'EF_CO2_DIESEL', 'lpg': 'EF_CO2_LPG', 'fo': 'EF_CO2_FO'}[code]
    gas = code in ('ng', 'lpg')
    ch4 = F(X, 'EF_CH4_GAS' if gas else 'EF_CH4_OIL'); n2o = F(X, 'EF_N2O_GAS' if gas else 'EF_N2O_OIL')
    return tj * (F(X, co2) + ch4 * F(X, 'GWP_CH4') + n2o * F(X, 'GWP_N2O')) / 1000


def energy_table(X):
    e = X['energy'].copy()
    e['gj'] = e.apply(lambda r: fuel_gj(X, r), axis=1)
    return e


def ghg(X):
    e = energy_table(X)
    rows = []
    for fy in YEARS:
        f = e[(e.fy == fy) & (e.kind == 'Fuel')]
        s1_fuel = sum(fuel_tco2e(X, r.source_code, r.gj) for r in f.itertuples())
        rf = X['ref'][X['ref'].fy == fy]
        gwp = {'R-410A': F(X, 'GWP_R410A'), 'HFC-134a': F(X, 'GWP_R134A')}
        s1_ref = sum(r.topup_kg / 1000 * gwp[r.gas] for r in rf.itertuples())
        grid = e[(e.fy == fy) & (e.source_code == 'grid')].quantity.sum()
        s2 = grid * F(X, f'GRID_{fy}')
        rows.append(dict(fy=fy, scope1_fuel=s1_fuel, scope1_refrigerant=s1_ref, scope1=s1_fuel + s1_ref, scope2=s2,
                         grid_mwh=grid))
    return pd.DataFrame(rows).set_index('fy')


def ghg_by_site(X):
    e = energy_table(X); out = []
    for fy in YEARS:
        for s in X['sites'].site_id:
            f = e[(e.fy == fy) & (e.site_id == s)]
            s1 = sum(fuel_tco2e(X, r.source_code, r.gj) for r in f[f.kind == 'Fuel'].itertuples())
            rf = X['ref'][(X['ref'].fy == fy) & (X['ref'].site_id == s)]
            s1 += sum(r.topup_kg / 1000 * (F(X, 'GWP_R410A') if r.gas == 'R-410A' else F(X, 'GWP_R134A')) for r in rf.itertuples())
            s2 = f[f.source_code == 'grid'].quantity.sum() * F(X, f'GRID_{fy}')
            out.append(dict(fy=fy, site_id=s, scope1=s1, scope2=s2))
    return pd.DataFrame(out)


# ================================================================= the calculation run
def run(write=True):
    X = load(); DEN = denominators(X); R = OrderedDict()

    def add(qid, title, df=None, note='', core='', **extra):
        R[qid] = Result(qid, title, df, note, core, extra)

    # ------------------------------------------------------------- SECTION A
    prof = X['profile']
    rows = [(i + 1, k, prof[k]) for i, k in enumerate([
        'Corporate Identity Number (CIN)', 'Name of the listed entity', 'Year of incorporation', 'Registered office address',
        'Corporate address', 'E-mail', 'Telephone', 'Website', 'Financial year for which reporting is being done',
        'Name of the stock exchange(s) where shares are listed', 'Paid-up capital', 'Contact person', 'Reporting boundary',
        'Name of assessment or assurance provider', 'Type of assessment or assurance obtained'])]
    add('A-I', 'Details of the listed entity', pd.DataFrame(rows, columns=['No.', 'Item', 'Response']))

    pl = X['prodl'].copy(); tot = pl['revenue_cr_FY2025-26'].sum()
    add('A-16', 'Details of business activities (accounting for 90% of the turnover)', pd.DataFrame([
        [1, prof['Main business activity'], prof['Description of business activity'], 100.0]],
        columns=['S. No.', 'Description of main activity', 'Description of business activity', '% of turnover of the entity']))
    nic = pl.groupby(['nic_code', 'nic_description'], as_index=False)['revenue_cr_FY2025-26'].sum()
    nic['% of total turnover contributed'] = (nic['revenue_cr_FY2025-26'] / tot * 100).round(1)
    prod_names = pl.groupby('nic_code').product_line.apply(lambda s: '; '.join(s)).to_dict()
    nic['Product / service'] = nic.nic_code.map(prod_names)
    nic = nic.sort_values('% of total turnover contributed', ascending=False).reset_index(drop=True)
    nic.insert(0, 'S. No.', range(1, len(nic) + 1))
    add('A-17', 'Products / services sold by the entity (accounting for 90% of the turnover)',
        nic[['S. No.', 'Product / service', 'nic_code', '% of total turnover contributed']].rename(columns={'nic_code': 'NIC code'}),
        note='NIC 2008 codes. Shares from the revenue by product line in data/product_lines.csv.')

    add('A-18', 'Number of locations where plants and / or operations / offices of the entity are situated', pd.DataFrame([
        ['National', prof['Plants: national'], prof['Offices: national'], int(prof['Plants: national']) + int(prof['Offices: national'])],
        ['International', prof['Plants: international'], prof['Offices: international'], 0]],
        columns=['Location', 'Number of plants', 'Number of offices', 'Total']))

    cu = X['cust']; sales = cu[f'sales_{CY}'].sum()
    exp_sales = cu[cu.customer_type.isin(['Export OEM', 'Related party (export)'])][f'sales_{CY}'].sum()
    add('A-19', 'Markets served by the entity', pd.DataFrame([
        ['a. Number of locations: National (no. of states)', prof['Number of states served (national)']],
        ['a. Number of locations: International (no. of countries)', prof['Number of countries served (international)']],
        ['b. Contribution of exports as a percentage of the total turnover of the entity', f"{pct(exp_sales, sales, 1)}%"],
        ['c. A brief on types of customers', prof['Types of customers']]], columns=['Item', 'Response']),
        note='Exports = sales to export OEMs and to the German subsidiary for resale, divided by sale of products (sales ledger).',
        export_pct=pct(exp_sales, sales, 1))

    end = FY_END[CY]; roll = on_roll(X, end)

    def ws_table(df):
        out = []
        for grp, cats, nm in [('EMPLOYEES', ('PE', 'OE'), 'employees'), ('WORKERS', ('PW', 'OW'), 'workers')]:
            for i, (c, lab) in enumerate([(cats[0], f'Permanent ({"D" if grp == "EMPLOYEES" else "F"})'),
                                          (cats[1], f'Other than permanent ({"E" if grp == "EMPLOYEES" else "G"})')], 1):
                s = df[df.category == c]; m, f, t = gsplit(s)
                out.append([grp, lab, t, m, pct(m, t, 1), f, pct(f, t, 1)])
            s = df[df.category.isin(cats)]; m, f, t = gsplit(s)
            out.append([grp, f'Total {nm} ({"D + E" if grp == "EMPLOYEES" else "F + G"})', t, m, pct(m, t, 1), f, pct(f, t, 1)])
        return pd.DataFrame(out, columns=['Group', 'Particulars', 'Total (A)', 'Male No. (B)', 'Male % (B / A)', 'Female No. (C)', 'Female % (C / A)'])

    add('A-20a', 'Employees and workers (including differently abled), as at 31 March 2026', ws_table(roll))
    add('A-20b', 'Differently abled employees and workers, as at 31 March 2026', ws_table(roll[roll.differently_abled == 'Yes']))

    b = X['board']; k = X['kmp'].merge(X['roster'][['person_id', 'gender']], on='person_id')
    add('A-21', 'Participation / inclusion / representation of women', pd.DataFrame([
        ['Board of Directors', len(b), int((b.gender == 'Female').sum()), pct((b.gender == 'Female').sum(), len(b), 1)],
        ['Key Management Personnel', len(k), int((k.gender == 'Female').sum()), pct((k.gender == 'Female').sum(), len(k), 1)]],
        columns=['Category', 'Total (A)', 'No. of females (B)', '% (B / A)']))

    def turnover(fy, cat):
        prev_end = FY_END[{'FY2025-26': 'FY2024-25', 'FY2024-25': 'FY2023-24', 'FY2023-24': 'FY2022-23'}[fy]]
        o = on_roll(X, prev_end); c = on_roll(X, FY_END[fy]); l = leavers(X, fy)
        res = []
        for g in ['Male', 'Female', None]:
            sel = (lambda d: d[(d.category == cat) & ((d.gender == g) if g else True)])
            avg = (len(sel(o)) + len(sel(c))) / 2
            res.append(pct(len(sel(l)), avg, 1))
        return res
    tr = []
    for lab, cat in [('Permanent employees', 'PE'), ('Permanent workers', 'PW')]:
        row = [lab]
        for fy in ['FY2025-26', 'FY2024-25', 'FY2023-24']:
            row += turnover(fy, cat)
        tr.append(row)
    cols = ['Category'] + [f'{fy} {g}' for fy in ['FY2025-26', 'FY2024-25', 'FY2023-24'] for g in ['Male', 'Female', 'Total']]
    add('A-22', 'Turnover rate for permanent employees and workers (%)', pd.DataFrame(tr, columns=cols),
        note='Turnover rate = leavers in the year / average of opening and closing headcount x 100 (Annexure 17 guidance).')

    add('A-23', 'Names of holding / subsidiary / associate companies / joint ventures', pd.DataFrame([
        [1, 'Trivenika Auto Components GmbH (fictional)', 'Subsidiary', 100, 'No']],
        columns=['S. No.', 'Name', 'Holding / Subsidiary / Associate / Joint Venture', '% of shares held', 'Participates in the business responsibility initiatives of the listed entity?']))


    # CSR obligation for FY2025-26 = 2% of average net profit of the three preceding years (FY2022-23 to FY2024-25).
    # FY2022-23 is not in the extract; we hold it in the profile of profits below.
    np3 = [221.40, fin(X, 'Net profit as per section 198, Companies Act 2013', 'FY2023-24'),
           fin(X, 'Net profit as per section 198, Companies Act 2013', 'FY2024-25')]
    csr_ob = round(0.02 * np.mean(np3), 2)
    add('A-24', 'CSR details', pd.DataFrame([
        ['(i) Whether CSR is applicable as per section 135 of Companies Act, 2013', 'Yes'],
        ['(ii) Turnover (Rs crore)', f"{fin(X, 'Revenue from operations', CY):,.2f}"],
        ['(iii) Net worth (Rs crore)', f"{fin(X, 'Net worth (closing)', CY):,.2f}"]], columns=['Item', 'Response']),
        csr_obligation_cr=csr_ob, csr_spent_cr=fin(X, 'CSR amount spent in the year', CY), np3=np3,
        note=f'CSR obligation FY2025-26 = 2% of average net profit (s.198) of FY2022-23 to FY2024-25 = Rs {csr_ob:.2f} crore; spent Rs {fin(X, "CSR amount spent in the year", CY):.2f} crore.')

    cm = X['comp']
    groups = ['Communities', 'Investors (other than shareholders)', 'Shareholders', 'Employees and workers', 'Customers', 'Value chain partners']
    rows = []
    for gname in groups:
        row = [gname, 'Yes']
        for fy in YEARS:
            s = cm[(cm.fy == fy) & (cm.stakeholder_group == gname)]
            row += [len(s), int((s.status_at_year_end == 'Pending').sum())]
        rows.append(row)
    add('A-25', 'Complaints / grievances on any of the principles under the National Guidelines on Responsible Business Conduct',
        pd.DataFrame(rows, columns=['Stakeholder group', 'Grievance redressal mechanism in place?',
                                    f'{CY} filed', f'{CY} pending at close', f'{PY_} filed', f'{PY_} pending at close']))

    # ------------------------------------------------------------- PRINCIPLE 1
    pt = X['ptrain'].copy(); pt['% of persons covered'] = (pt.persons_covered / pt.headcount_31_mar_2026 * 100).round(1)
    add('P1-E1', 'Percentage coverage by training and awareness programmes on any of the principles during the financial year',
        pt[['segment', 'programmes', 'topics', '% of persons covered']].rename(columns={
            'segment': 'Segment', 'programmes': 'Total number of training and awareness programmes held',
            'topics': 'Topics / principles covered under the training and its impact'}))

    def days_payable(fy):
        ap = fin(X, 'Trade payables (closing)', fy)
        cogs = fin(X, 'Cost of materials consumed', fy) + fin(X, 'Purchase of stock-in-trade', fy) + fin(X, 'Other expenses (procured goods and services)', fy)
        return round(ap * 365 / cogs, 1), ap, cogs
    dp = {fy: days_payable(fy) for fy in YEARS}
    add('P1-E8', 'Number of days of accounts payables ((accounts payable x 365) / cost of goods / services procured)',
        pd.DataFrame([['Number of days of accounts payables', dp[CY][0], dp[PY_][0]]], columns=['Parameter', CY, PY_]),
        core='8', note='Accounts payable = closing trade payables. Cost of goods and services procured = cost of materials consumed + purchase of stock-in-trade + other expenses for procured goods and services.',
        detail=dp)

    sp = X['sup']; rows = []
    op = {}
    for fy in YEARS:
        s = sp[sp[f'spend_{fy}'] > 0]; tot = s[f'spend_{fy}'].sum()
        th = s[s.trading_house == 'Yes']; th_tot = th[f'spend_{fy}'].sum()
        top10_th = th.nlargest(10, f'spend_{fy}')[f'spend_{fy}'].sum()
        c = X['cust']; ctot = c[f'sales_{fy}'].sum()
        dl = c[c.customer_type == 'Dealer / distributor']; dl_tot = dl[f'sales_{fy}'].sum()
        top10_dl = dl.nlargest(10, f'sales_{fy}')[f'sales_{fy}'].sum()
        op[fy] = [
            pct(th_tot, tot), len(th), pct(top10_th, th_tot),
            pct(dl_tot, ctot), len(dl), pct(top10_dl, dl_tot),
            pct(s[s.related_party == 'Yes'][f'spend_{fy}'].sum(), tot), pct(c[c.related_party == 'Yes'][f'sales_{fy}'].sum(), ctot),
            pct(fin(X, 'Loans and advances given to related parties', fy), fin(X, 'Loans and advances given (total)', fy)),
            pct(fin(X, 'Investments in related parties', fy), fin(X, 'Investments made (total, non-current and current)', fy))]
    labels = [('Concentration of purchases', 'a. Purchases from trading houses as % of total purchases'),
              ('Concentration of purchases', 'b. Number of trading houses where purchases are made from'),
              ('Concentration of purchases', 'c. Purchases from top 10 trading houses as % of total purchases from trading houses'),
              ('Concentration of sales', 'a. Sales to dealers / distributors as % of total sales'),
              ('Concentration of sales', 'b. Number of dealers / distributors to whom sales are made'),
              ('Concentration of sales', 'c. Sales to top 10 dealers / distributors as % of total sales to dealers / distributors'),
              ('Share of RPTs in', 'a. Purchases (purchases with related parties / total purchases)'),
              ('Share of RPTs in', 'b. Sales (sales to related parties / total sales)'),
              ('Share of RPTs in', 'c. Loans and advances (loans and advances given to related parties / total loans and advances)'),
              ('Share of RPTs in', 'd. Investments (investments in related parties / total investments made)')]
    add('P1-E9', 'Openness of business: concentration of purchases and sales with trading houses, dealers and related parties, with loans and advances and investments with related parties',
        pd.DataFrame([[a, b_, op[CY][i], op[PY_][i]] for i, (a, b_) in enumerate(labels)], columns=['Parameter', 'Metrics', CY, PY_]),
        core='9', note='Purchases = goods and services bought from suppliers (purchase ledger). Sales = sale of products (sales ledger).')

    # ------------------------------------------------------------- PRINCIPLE 2
    rd = {fy: pct(fin(X, 'R&D on technologies that improve environmental and social impacts', fy), fin(X, 'Total R&D expenditure', fy), 1) for fy in YEARS}
    cx = {fy: pct(fin(X, 'Capex on technologies that improve environmental and social impacts', fy), fin(X, 'Total capital expenditure', fy), 1) for fy in YEARS}
    add('P2-E1', 'Percentage of R&D and capital expenditure (capex) investments in specific technologies to improve the environmental and social impacts of product and processes',
        pd.DataFrame([['R&D', rd[CY], rd[PY_], 'Lightweight forged and die-cast parts for EVs; low-friction gear finishing; coolant-free dry machining trials'],
                      ['Capex', cx[CY], cx[PY_], 'Rooftop solar; furnace oil to natural gas switch at Pithampur; induction billet heaters; ZLD upgrade at Sanand; press guarding']],
                     columns=['Item', f'{CY} (%)', f'{PY_} (%)', 'Details of improvements in environmental and social impacts']))
    inp = sp[sp.input_material == 'Yes']
    rec = {fy: pct((inp[f'spend_{fy}'] * inp.recycled_content_pct / 100).sum(), inp[f'spend_{fy}'].sum(), 1) for fy in YEARS}
    add('P2-L3', 'Percentage of recycled or reused input material to total material (by value) used in production',
        pd.DataFrame([['Steel bars, aluminium alloy ingots and packaging (recycled content declared by suppliers)', rec[CY], rec[PY_]]],
                     columns=['Indicate input material', f'{CY} (%)', f'{PY_} (%)']),
        note='Value-weighted recycled content from supplier declarations in data/suppliers.csv.')

    # ------------------------------------------------------------- PRINCIPLE 3
    pyr = X['py']; cur = pyr[pyr.fy == CY]
    wb_rows = []
    for grp, cats in [('Employees', ('PE', 'OE')), ('Workers', ('PW', 'OW'))]:
        for c, lab in zip(cats, ['Permanent', 'Other than permanent']):
            for g in ['Male', 'Female', 'Total']:
                s = cur[(cur.category == c) & ((cur.gender == g) if g != 'Total' else True)]
                t = len(s); row = [grp, lab, g, t]
                for col in ['health_insurance', 'accident_insurance', 'maternity_benefit', 'paternity_benefit', 'day_care_access']:
                    n = int(yes(s[col]).sum())
                    if col == 'maternity_benefit' and g == 'Male' or col == 'paternity_benefit' and g == 'Female':
                        row += ['N.A.', 'N.A.']
                    else:
                        row += [n, pct(n, t, 1)]
                wb_rows.append(row)
    cols = ['Group', 'Category', 'Gender', 'Total (A)']
    for nm in ['Health insurance', 'Accident insurance', 'Maternity benefits', 'Paternity benefits', 'Day care facilities']:
        cols += [f'{nm} No.', f'{nm} %']
    add('P3-E1ab', 'Details of measures for the well-being of employees (a) and workers (b), as at 31 March 2026', pd.DataFrame(wb_rows, columns=cols))
    wbc = {fy: (X['wb'][fy].sum(), pct(X['wb'][fy].sum(), fin(X, 'Revenue from operations', fy), 2)) for fy in YEARS}
    add('P3-E1c', 'Spending on measures towards well-being of employees and workers (including permanent and other than permanent)',
        pd.DataFrame([['Cost incurred on well-being measures as a % of total revenue of the company', wbc[CY][1], wbc[PY_][1]]],
                     columns=['Parameter', CY, PY_]), core='5',
        note=f'Well-being cost Rs {wbc[CY][0]:.2f} crore (FY2025-26) and Rs {wbc[PY_][0]:.2f} crore (FY2024-25) from data/wellbeing_costs.csv; denominator revenue from operations.')

    ret = []
    for lab, col in [('PF', 'pf_covered'), ('Gratuity', 'gratuity_covered'), ('ESI', 'esi_covered')]:
        row = [lab]
        for fy in YEARS:
            s = pyr[pyr.fy == fy]
            e = s[s.category.isin(['PE', 'OE'])]; w = s[s.category.isin(['PW', 'OW'])]
            row += [pct(yes(e[col]).sum(), len(e), 1), pct(yes(w[col]).sum(), len(w), 1), 'Y']
        ret.append(row)
    ret.append(['Others (NPS, on request)', 'N.A.', 'N.A.', 'N.A.', 'N.A.', 'N.A.', 'N.A.'])
    add('P3-E2', 'Details of retirement benefits, for current and previous financial year', pd.DataFrame(ret, columns=[
        'Benefits', f'{CY} employees covered (% of total)', f'{CY} workers covered (% of total)', f'{CY} deducted and deposited with the authority (Y/N/N.A.)',
        f'{PY_} employees covered (% of total)', f'{PY_} workers covered (% of total)', f'{PY_} deducted and deposited with the authority (Y/N/N.A.)']),
        note='ESI covers people whose monthly gross wage is Rs 21,000 or less; PF for contract workers is deposited by contractors and checked monthly by the company.')

    rr = []
    for g in ['Male', 'Female', 'Total']:
        row = [g]
        for c in ['PE', 'PW']:
            s = cur[(cur.category == c) & (cur.took_parental_leave == 'Yes') & ((cur.gender == g) if g != 'Total' else True)]
            back = s[s.returned_after_leave == 'Yes']
            row += [pct(len(back), len(s), 1), pct(int((back.retained_12m_after_return == 'Yes').sum()), len(back), 1)]
        rr.append(row)
    add('P3-E5', 'Return to work and retention rates of permanent employees and workers that took parental leave',
        pd.DataFrame(rr, columns=['Gender', 'Permanent employees: return to work rate (%)', 'Permanent employees: retention rate (%)',
                                  'Permanent workers: return to work rate (%)', 'Permanent workers: retention rate (%)']),
        note='Return to work rate = returned / took leave; retention rate = still employed 12 months after return / returned (GRI 401-3 method).')

    um = []
    for lab, c in [('Total permanent employees', 'PE'), ('Total permanent workers', 'PW')]:
        for g in ['Total', 'Male', 'Female']:
            row = [lab if g == 'Total' else f'  - {g}']
            for fy in YEARS:
                s = pyr[(pyr.fy == fy) & (pyr.category == c) & ((pyr.gender == g) if g != 'Total' else True)]
                n = int(yes(s.union_member).sum()); row += [len(s), n, pct(n, len(s), 1)]
            um.append(row)
    add('P3-E7', 'Membership of employees and workers in association(s) or unions recognised by the listed entity',
        pd.DataFrame(um, columns=['Category', f'{CY} total (A)', f'{CY} members (B)', f'{CY} % (B / A)', f'{PY_} total (C)', f'{PY_} members (D)', f'{PY_} % (D / C)']))

    trn = []
    for grp, cats in [('Employees', ('PE', 'OE')), ('Workers', ('PW', 'OW'))]:
        for g in ['Male', 'Female', 'Total']:
            row = [grp, g]
            for fy in YEARS:
                s = pyr[(pyr.fy == fy) & pyr.category.isin(cats) & ((pyr.gender == g) if g != 'Total' else True)]
                hs = int(yes(s.hs_training).sum()); sk = int(yes(s.skill_training).sum())
                row += [len(s), hs, pct(hs, len(s), 1), sk, pct(sk, len(s), 1)]
            trn.append(row)
    add('P3-E8', 'Details of training given to employees and workers', pd.DataFrame(trn, columns=[
        'Group', 'Gender', f'{CY} total (A)', f'{CY} health and safety measures No. (B)', f'{CY} % (B / A)', f'{CY} skill upgradation No. (C)', f'{CY} % (C / A)',
        f'{PY_} total (D)', f'{PY_} health and safety measures No. (E)', f'{PY_} % (E / D)', f'{PY_} skill upgradation No. (F)', f'{PY_} % (F / D)']))

    cr = []
    for grp, cats in [('Employees', ('PE', 'OE')), ('Workers', ('PW', 'OW'))]:
        for g in ['Male', 'Female', 'Total']:
            row = [grp, g]
            for fy in YEARS:
                s = pyr[(pyr.fy == fy) & pyr.category.isin(cats) & ((pyr.gender == g) if g != 'Total' else True)]
                n = int(yes(s.career_review).sum()); row += [len(s), n, pct(n, len(s), 1)]
            cr.append(row)
    add('P3-E9', 'Details of performance and career development reviews of employees and workers', pd.DataFrame(cr, columns=[
        'Group', 'Gender', f'{CY} total (A)', f'{CY} No. (B)', f'{CY} % (B / A)', f'{PY_} total (C)', f'{PY_} No. (D)', f'{PY_} % (D / C)']))

    inc = X['inc']; hrs = X['hours']; saf = []; saf_d = {}
    for fy in YEARS:
        for grp in ['Employees', 'Workers']:
            s = inc[(inc.fy == fy) & (inc.group == grp)]
            h = hrs[(hrs.fy == fy) & (hrs.group == grp)].person_hours.sum()
            lti = int(s.incident_type.isin(['Lost time injury', 'High-consequence injury', 'Fatality']).sum())
            saf_d[(fy, grp)] = dict(
                ltifr=round(lti * 1e6 / h, 2), hours=h, lti=lti,
                recordable=int(s.incident_type.isin(['Lost time injury', 'High-consequence injury', 'Fatality', 'Medical treatment case', 'Restricted work case']).sum()),
                fatalities=int((s.incident_type == 'Fatality').sum()),
                high_consequence=int((s.incident_type == 'High-consequence injury').sum()))
    for lab, key in [('Lost Time Injury Frequency Rate (LTIFR) (per one million-person hours worked)', 'ltifr'),
                     ('Total recordable work-related injuries', 'recordable'), ('No. of fatalities', 'fatalities'),
                     ('High consequence work-related injury or ill-health (excluding fatalities)', 'high_consequence')]:
        for grp in ['Employees', 'Workers']:
            saf.append([lab, grp, saf_d[(CY, grp)][key], saf_d[(PY_, grp)][key]])
    add('P3-E11', 'Details of safety related incidents', pd.DataFrame(saf, columns=['Safety incident / number', 'Category', CY, PY_]), core='5',
        note='LTIFR counts lost time injuries, high-consequence injuries and fatalities; person-hours from time-office records and contractor muster rolls.',
        detail=saf_d)

    def comp_table(topics, qid, title):
        rows = []
        for t in topics:
            row = [t]
            for fy in YEARS:
                s = cm[(cm.fy == fy) & (cm.topic == t)]
                row += [len(s), int((s.status_at_year_end == 'Pending').sum()), 'Resolved through the plant grievance committee' if len(s) else 'Nil']
            rows.append(row)
        add(qid, title, pd.DataFrame(rows, columns=['Category', f'{CY} filed', f'{CY} pending resolution at end of year', f'{CY} remarks',
                                                    f'{PY_} filed', f'{PY_} pending resolution at end of year', f'{PY_} remarks']))
    comp_table(['Working conditions', 'Health and safety'], 'P3-E13', 'Number of complaints on working conditions and health and safety made by employees and workers')
    add('P3-E14', 'Assessments for the year', pd.DataFrame([
        ['Health and safety practices', 100], ['Working conditions', 100]],
        columns=['Item', '% of plants and offices that were assessed (by entity or statutory authorities or third parties)']))
    rehab = pd.DataFrame([['Employees', saf_d[(CY, 'Employees')]['fatalities'] + saf_d[(CY, 'Employees')]['high_consequence'],
                           saf_d[(PY_, 'Employees')]['fatalities'] + saf_d[(PY_, 'Employees')]['high_consequence'], 0, 0],
                          ['Workers', saf_d[(CY, 'Workers')]['fatalities'] + saf_d[(CY, 'Workers')]['high_consequence'],
                           saf_d[(PY_, 'Workers')]['fatalities'] + saf_d[(PY_, 'Workers')]['high_consequence'], 2, 1]],
                         columns=['Category', f'Total affected {CY}', f'Total affected {PY_}', f'Rehabilitated or family member placed {CY}', f'Rehabilitated or family member placed {PY_}'])
    add('P3-L3', 'Number of employees / workers having suffered high consequence work-related injury / ill-health / fatalities, who have been rehabilitated and placed in suitable employment or whose family members have been placed in suitable employment', rehab,
        note='Placement figures come from the HR rehabilitation register (company input).')
    tot_sp = sp[f'spend_{CY}'].sum()
    vca = {k: pct(sp[sp[col] == 'Yes'][f'spend_{CY}'].sum(), tot_sp, 1) for k, col in
           [('hs_wc', 'assessed_hs_wc'), ('hr', 'assessed_human_rights'), ('env', 'assessed_environment'), ('trained', 'trained_on_principles')]}
    add('P3-L5', 'Details on assessment of value chain partners', pd.DataFrame([
        ['Health and safety practices', vca['hs_wc']], ['Working conditions', vca['hs_wc']]],
        columns=['Item', '% of value chain partners (by value of business done with such partners) that were assessed']))
    add('P1-L1', 'Awareness programmes conducted for value chain partners on any of the principles during the financial year', pd.DataFrame([
        [6, 'Code of conduct and anti-bribery (P1); safety and labour standards (P3, P5); energy and waste (P6)', vca['trained']]],
        columns=['Total number of awareness programmes held', 'Topics / principles covered under the training', '% of value chain partners covered (by value of business done with such partners) under the awareness programmes']))

    # ------------------------------------------------------------- PRINCIPLE 5
    hr = []
    for grp, cats in [('Employees', ('PE', 'OE')), ('Workers', ('PW', 'OW'))]:
        for lab, cs in [('Permanent', cats[:1]), ('Other than permanent', cats[1:]), (f'Total {grp.lower()}', cats)]:
            row = [grp, lab]
            for fy in YEARS:
                s = pyr[(pyr.fy == fy) & pyr.category.isin(cs)]; n = int(yes(s.human_rights_training).sum())
                row += [len(s), n, pct(n, len(s), 1)]
            hr.append(row)
    add('P5-E1', 'Employees and workers who have been provided training on human rights issues and policy(ies) of the entity',
        pd.DataFrame(hr, columns=['Group', 'Category', f'{CY} total (A)', f'{CY} No. covered (B)', f'{CY} % (B / A)', f'{PY_} total (C)', f'{PY_} No. covered (D)', f'{PY_} % (D / C)']))

    mw = []
    for grp, cats in [('Employees', ('PE', 'OE')), ('Workers', ('PW', 'OW'))]:
        for c, lab in zip(cats, ['Permanent', 'Other than permanent']):
            for g in ['Male', 'Female']:
                row = [grp, lab, g]
                for fy in YEARS:
                    s = pyr[(pyr.fy == fy) & (pyr.category == c) & (pyr.gender == g)]
                    eq = int(yes(s.paid_equal_to_min_wage).sum()); mo = len(s) - eq
                    row += [len(s), eq, pct(eq, len(s), 1), mo, pct(mo, len(s), 1)]
                mw.append(row)
    add('P5-E2', 'Details of minimum wages paid to employees and workers', pd.DataFrame(mw, columns=[
        'Group', 'Category', 'Gender', f'{CY} total (A)', f'{CY} equal to minimum wage No. (B)', f'{CY} % (B / A)', f'{CY} more than minimum wage No. (C)', f'{CY} % (C / A)',
        f'{PY_} total (D)', f'{PY_} equal to minimum wage No. (E)', f'{PY_} % (E / D)', f'{PY_} more than minimum wage No. (F)', f'{PY_} % (F / D)']),
        note='Minimum wage = notified state minimum wage for skilled workers in the plant\'s state (company input, monthly x 12).')

    md = []
    kmp_ids = set(X['kmp'].person_id)
    sets = [('Board of Directors (BoD)', b.rename(columns={'remuneration_inr': 'w'})[['gender', 'w']]),
            ('Key Managerial Personnel', cur[cur.person_id.isin(kmp_ids)].rename(columns={'annual_gross_wage_inr': 'w'})[['gender', 'w']]),
            ('Employees other than BoD and KMP', cur[(cur.category == 'PE') & ~cur.person_id.isin(kmp_ids)].rename(columns={'annual_gross_wage_inr': 'w'})[['gender', 'w']]),
            ('Workers', cur[cur.category == 'PW'].rename(columns={'annual_gross_wage_inr': 'w'})[['gender', 'w']])]
    for lab, s in sets:
        row = [lab]
        for g in ['Male', 'Female']:
            t = s[s.gender == g]; row += [len(t), round(float(t.w.median()), -2) if len(t) else 0]
        md.append(row)
    add('P5-E3a', 'Median remuneration / salary / wages (Rs, FY2025-26)', pd.DataFrame(md, columns=[
        'Category', 'Male number', 'Male median remuneration (Rs)', 'Female number', 'Female median remuneration (Rs)']),
        note='Board includes the two executive directors (paid as KMP). Employees and workers medians use permanent staff on the rolls at 31 March 2026.')
    gw = {}
    for fy in YEARS:
        s = pyr[pyr.fy == fy]
        gw[fy] = pct(s[s.gender == 'Female'].annual_gross_wage_inr.sum(), s.annual_gross_wage_inr.sum(), 2)
    add('P5-E3b', 'Gross wages paid to females as % of total wages paid by the entity', pd.DataFrame(
        [['Gross wages paid to females as % of total wages', gw[CY], gw[PY_]]], columns=['Parameter', CY, PY_]), core='6',
        note='Wages of permanent and other than permanent employees and workers on the rolls at year end (annualised).')
    comp_table(['Sexual harassment', 'Discrimination at workplace', 'Child labour', 'Forced labour / involuntary labour', 'Wages',
                'Other human rights-related issues'], 'P5-E6', 'Number of complaints made by employees and workers')
    posh = []
    for fy in YEARS:
        s = cm[(cm.fy == fy) & (cm.topic == 'Sexual harassment')]
        fem = (pyr[pyr.fy == fy].gender == 'Female').sum()
        posh.append((len(s), pct(len(s), fem, 2), int((s.upheld == 'Yes').sum())))
    add('P5-E7', 'Complaints filed under the Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013 (POSH)',
        pd.DataFrame([['Total complaints reported under POSH (A)', posh[0][0], posh[1][0]],
                      ['Complaints on POSH as a % of female employees / workers', posh[0][1], posh[1][1]],
                      ['Complaints on POSH upheld', posh[0][2], posh[1][2]]], columns=['Parameter', CY, PY_]), core='6')
    add('P5-E10', 'Assessments for the year', pd.DataFrame([[t, 100] for t in ['Child labour', 'Forced / involuntary labour', 'Sexual harassment', 'Discrimination at workplace', 'Wages', 'Others: freedom of association']],
                                                        columns=['Item', '% of plants and offices that were assessed (by entity or statutory authorities or third parties)']))
    add('P5-L4', 'Details on assessment of value chain partners', pd.DataFrame([[t, vca['hr']] for t in ['Sexual harassment', 'Discrimination at workplace', 'Child labour', 'Forced labour / involuntary labour', 'Wages']],
                                                                            columns=['Item', '% of value chain partners (by value of business done with such partners) that were assessed']))

    # ------------------------------------------------------------- PRINCIPLE 6
    e = energy_table(X); en = {}
    for fy in YEARS:
        s = e[e.fy == fy]
        A = s[(s.kind == 'Electricity') & (s.renewable == 'Renewable')].gj.sum()
        Bf = s[(s.kind == 'Fuel') & (s.renewable == 'Renewable')].gj.sum()
        Dg = s[(s.kind == 'Electricity') & (s.renewable == 'Non-renewable')].gj.sum()
        Ef = s[(s.kind == 'Fuel') & (s.renewable == 'Non-renewable')].gj.sum()
        tot = A + Bf + Dg + Ef
        en[fy] = dict(A=A, B=Bf, C=0.0, ren=A + Bf, D=Dg, E=Ef, F=0.0, nonren=Dg + Ef, total=tot, ren_share=pct(A + Bf, tot, 1),
                      **{f'int_{k}': v for k, v in intensities(tot, DEN[fy]).items()})
    rows = [('From renewable sources', 'Total electricity consumption (A)', 'A'), ('From renewable sources', 'Total fuel consumption (B)', 'B'),
            ('From renewable sources', 'Energy consumption through other sources (C)', 'C'),
            ('From renewable sources', 'Total energy consumed from renewable sources (A+B+C)', 'ren'),
            ('From non-renewable sources', 'Total electricity consumption (D)', 'D'), ('From non-renewable sources', 'Total fuel consumption (E)', 'E'),
            ('From non-renewable sources', 'Energy consumption through other sources (F)', 'F'),
            ('From non-renewable sources', 'Total energy consumed from non-renewable sources (D+E+F)', 'nonren'),
            ('Total', 'Total energy consumed (A+B+C+D+E+F)', 'total'),
            ('Intensity', 'Energy intensity per rupee of turnover (GJ per Rs crore of revenue from operations)', 'int_per_crore'),
            ('Intensity', 'Energy intensity per rupee of turnover adjusted for PPP (GJ per US$ million PPP)', 'int_per_usd_ppp_mn'),
            ('Intensity', 'Energy intensity in terms of physical output (GJ per tonne of components dispatched)', 'int_per_t')]
    add('P6-E1', 'Details of total energy consumption (in gigajoules) and energy intensity', pd.DataFrame(
        [[a, b_, round(en[CY][k], 4 if k.startswith('int') else 0), round(en[PY_][k], 4 if k.startswith('int') else 0)] for a, b_, k in rows],
        columns=['Group', 'Parameter', CY, PY_]), core='3', detail=en,
        note=f'Renewable share of total energy: {en[CY]["ren_share"]}% in FY2025-26 and {en[PY_]["ren_share"]}% in FY2024-25. Natural gas converted from MMBTU (GCV) to GJ (NCV) at 0.90; diesel, LPG and furnace oil at IPCC 2006 net calorific values.')

    wt = X['water']; wa = {}
    for fy in YEARS:
        s = wt[wt.fy == fy]
        wd = s[s.flow == 'withdrawal'].groupby('source_or_destination').kl.sum()
        dis = s[s.flow == 'discharge']
        tot_w = wd.sum(); tot_d = dis.kl.sum(); cons = tot_w - tot_d
        wa[fy] = dict(surface=wd.get('Surface water', 0), ground=wd.get('Groundwater', 0), third=wd.get('Third-party water', 0),
                      sea=wd.get('Seawater / desalinated water', 0), others=wd.get('Others (harvested rainwater)', 0), withdrawal=tot_w,
                      consumption=cons, discharge=tot_d,
                      dis_third_treated=dis[dis.source_or_destination == 'Sent to third-parties'].kl.sum(),
                      dis_third_untreated=dis[dis.source_or_destination == 'Sent to third-parties (untreated)'].kl.sum(),
                      **{f'int_{k}': v for k, v in intensities(cons, DEN[fy]).items()})
    rows = [('Water withdrawal by source (in kL)', '(i) Surface water', 'surface'), ('Water withdrawal by source (in kL)', '(ii) Groundwater', 'ground'),
            ('Water withdrawal by source (in kL)', '(iii) Third party water', 'third'), ('Water withdrawal by source (in kL)', '(iv) Seawater / desalinated water', 'sea'),
            ('Water withdrawal by source (in kL)', '(v) Others (harvested rainwater)', 'others'),
            ('Total', 'Total volume of water withdrawal (in kL) (i + ii + iii + iv + v)', 'withdrawal'),
            ('Total', 'Total volume of water consumption (in kL)', 'consumption'),
            ('Intensity', 'Water intensity per rupee of turnover (kL per Rs crore of revenue from operations)', 'int_per_crore'),
            ('Intensity', 'Water intensity per rupee of turnover adjusted for PPP (kL per US$ million PPP)', 'int_per_usd_ppp_mn'),
            ('Intensity', 'Water intensity in terms of physical output (kL per tonne)', 'int_per_t')]
    add('P6-E3', 'Disclosures related to water', pd.DataFrame(
        [[a, b_, round(wa[CY][k], 4 if k.startswith('int') else 0), round(wa[PY_][k], 4 if k.startswith('int') else 0)] for a, b_, k in rows],
        columns=['Group', 'Parameter', CY, PY_]), core='2', detail=wa,
        note='Water consumption = withdrawal minus discharge (ISF Industry Standards). Intensities use consumption.')
    rows = [['(i) To surface water', 'No treatment', 0, 0], ['(i) To surface water', 'With treatment', 0, 0],
            ['(ii) To groundwater', 'No treatment', 0, 0], ['(ii) To groundwater', 'With treatment', 0, 0],
            ['(iii) To seawater', 'No treatment', 0, 0], ['(iii) To seawater', 'With treatment', 0, 0],
            ['(iv) Sent to third-parties', 'No treatment (domestic sewage to municipal sewer)', wa[CY]['dis_third_untreated'], wa[PY_]['dis_third_untreated']],
            ['(iv) Sent to third-parties', 'With treatment: secondary (own ETP and STP), then CETP', wa[CY]['dis_third_treated'], wa[PY_]['dis_third_treated']],
            ['(v) Others', 'No treatment', 0, 0], ['(v) Others', 'With treatment', 0, 0],
            ['Total water discharged (in kL)', '', wa[CY]['discharge'], wa[PY_]['discharge']]]
    add('P6-E4', 'Water discharged by destination and level of treatment (in kL)', pd.DataFrame(rows, columns=['Destination', 'Treatment', CY, PY_]), core='2')

    ar = X['air'].copy(); ar['t'] = ar.conc_mg_nm3 * ar.flow_nm3_h * ar.hours / 1e9
    airt = ar.groupby(['fy', 'pollutant']).t.sum().unstack(0)
    rows = [[p, 'tonnes', round(float(airt.at[p, CY]), 2), round(float(airt.at[p, PY_]), 2)] for p in ['NOx', 'SOx', 'PM']]
    rows += [['Persistent organic pollutants (POP)', '-', 'Not monitored (not a notified parameter for these stacks)', 'Not monitored'],
             ['Volatile organic compounds (VOC)', '-', 'Not monitored (not a notified parameter for these stacks)', 'Not monitored'],
             ['Hazardous air pollutants (HAP)', '-', 'Not monitored (not a notified parameter for these stacks)', 'Not monitored']]
    add('P6-E6', 'Details of air emissions (other than GHG emissions)', pd.DataFrame(rows, columns=['Parameter', 'Unit', CY, PY_]),
        note='Tonnes = average concentration (mg/Nm3) x flow (Nm3/h) x operating hours, summed over quarterly stack monitoring reports.')

    G = ghg(X); gh = {}
    for fy in YEARS:
        t = G.at[fy, 'scope1'] + G.at[fy, 'scope2']
        oa = e[(e.fy == fy) & (e.source_code == 'ppa')].quantity.sum() * F(X, f'GRID_{fy}')
        gh[fy] = dict(scope1=G.at[fy, 'scope1'], scope2=G.at[fy, 'scope2'], total=t, s1_fuel=G.at[fy, 'scope1_fuel'], oa_loc=oa,
                      s1_ref=G.at[fy, 'scope1_refrigerant'], **{f'int_{k}': v for k, v in intensities(t, DEN[fy]).items()})
    rows = [('Total Scope 1 emissions (break-up of the GHG into CO2, CH4, N2O, HFCs, PFCs, SF6, NF3, if available)', 'tCO2e', 'scope1'),
            ('Total Scope 2 emissions (grid factor on electricity bought from the distribution company)', 'tCO2e', 'scope2'),
            ('Total Scope 1 and Scope 2 emissions', 'tCO2e', 'total'),
            ('Total Scope 1 and Scope 2 emission intensity per rupee of turnover', 'tCO2e per Rs crore of revenue from operations', 'int_per_crore'),
            ('Total Scope 1 and Scope 2 emission intensity per rupee of turnover adjusted for PPP', 'tCO2e per US$ million PPP', 'int_per_usd_ppp_mn'),
            ('Total Scope 1 and Scope 2 emission intensity in terms of physical output', 'tCO2e per tonne of components dispatched', 'int_per_t')]
    add('P6-E7', 'Details of greenhouse gas emissions (Scope 1 and Scope 2 emissions) and its intensity', pd.DataFrame(
        [[a, u, round(gh[CY][k], 4 if k.startswith('int') else 0), round(gh[PY_][k], 4 if k.startswith('int') else 0)] for a, u, k in rows],
        columns=['Parameter', 'Unit', CY, PY_]), core='1', detail=gh,
        note=(f"Scope 1 = fuels (CO2, CH4, N2O, IPCC 2006 factors, AR6 GWPs) {gh[CY]['s1_fuel']:,.0f} t plus refrigerant top-ups (HFCs) {gh[CY]['s1_ref']:,.0f} t in FY2025-26. "
              f"Scope 2 = electricity bought from the distribution company x CEA grid factor, CEA v22.0 (0.710 t/MWh FY2024-25; 0.675 t/MWh FY2025-26). FY2024-25 is restated from 0.727 (FY2023-24, the latest value at first filing). "
              f"Rooftop solar is self-generated (no Scope 2). Green open access electricity is counted at zero because the company holds the green attributes under the Green Energy Open Access Rules, 2022; "
              f"on a pure location-based method it would add {gh[CY]['oa_loc']:,.0f} t in FY2025-26."))

    ws = X['waste']; wsd = {}
    cats = [('A', 'Plastic waste (A)'), ('B', 'E-waste (B)'), ('C', 'Bio-medical waste (C)'), ('D', 'Construction and demolition waste (D)'),
            ('E', 'Battery waste (E)'), ('F', 'Radioactive waste (F)'), ('G', 'Other hazardous waste (G)'), ('H', 'Other non-hazardous waste generated (H)')]
    for fy in YEARS:
        s = ws[ws.fy == fy]; d = {c: s[s.brsr_category == c].tonnes.sum() for c, _ in cats}
        d['total'] = s.tonnes.sum()
        for r_ in ['Recycled', 'Reused', 'Other recovery operations', 'Incineration', 'Landfilling', 'Other disposal operations']:
            d[r_] = s[s.route == r_].tonnes.sum()
        d['recovered'] = d['Recycled'] + d['Reused'] + d['Other recovery operations']
        d['disposed'] = d['Incineration'] + d['Landfilling'] + d['Other disposal operations']
        d.update({f'int_{k}': v for k, v in intensities(d['total'], DEN[fy]).items()})
        d['recovery_rate'] = pct(d['recovered'], d['total'], 1)
        wsd[fy] = d
    rows = [('Total waste generated (in metric tonnes)', lab, c) for c, lab in cats]
    rows += [('Total waste generated (in metric tonnes)', 'Total (A + B + C + D + E + F + G + H)', 'total'),
             ('Intensity', 'Waste intensity per rupee of turnover (t per Rs crore of revenue from operations)', 'int_per_crore'),
             ('Intensity', 'Waste intensity per rupee of turnover adjusted for PPP (t per US$ million PPP)', 'int_per_usd_ppp_mn'),
             ('Intensity', 'Waste intensity in terms of physical output (t per tonne dispatched)', 'int_per_t'),
             ('Waste recovered through recycling, re-using or other recovery operations (in metric tonnes)', '(i) Recycled', 'Recycled'),
             ('Waste recovered through recycling, re-using or other recovery operations (in metric tonnes)', '(ii) Re-used', 'Reused'),
             ('Waste recovered through recycling, re-using or other recovery operations (in metric tonnes)', '(iii) Other recovery operations', 'Other recovery operations'),
             ('Waste recovered through recycling, re-using or other recovery operations (in metric tonnes)', 'Total', 'recovered'),
             ('Waste disposed by nature of disposal method (in metric tonnes)', '(i) Incineration', 'Incineration'),
             ('Waste disposed by nature of disposal method (in metric tonnes)', '(ii) Landfilling', 'Landfilling'),
             ('Waste disposed by nature of disposal method (in metric tonnes)', '(iii) Other disposal operations', 'Other disposal operations'),
             ('Waste disposed by nature of disposal method (in metric tonnes)', 'Total', 'disposed')]
    add('P6-E9', 'Details related to waste management by the entity', pd.DataFrame(
        [[a, b_, round(wsd[CY][k], 4 if k.startswith('int') else 1), round(wsd[PY_][k], 4 if k.startswith('int') else 1)] for a, b_, k in rows],
        columns=['Group', 'Parameter', CY, PY_]), core='4', detail=wsd,
        note='Every stream in the waste register is either recovered or disposed in the year, so recovered plus disposed equals generated.')

    # water stress (leadership 1)
    stressed = X['sites'][X['sites'].water_stressed == 'Yes']
    rows = []
    for fy in YEARS:
        s = wt[(wt.fy == fy) & wt.site_id.isin(stressed.site_id)]
        wd = s[s.flow == 'withdrawal'].groupby('source_or_destination').kl.sum(); dis = s[s.flow == 'discharge'].kl.sum()
        out_t = X['prod'][(X['prod'].fy == fy) & X['prod'].site_id.isin(stressed.site_id)].output_t.sum()
        rows.append(dict(fy=fy, surface=wd.get('Surface water', 0), ground=wd.get('Groundwater', 0), third=wd.get('Third-party water', 0),
                         sea=0, others=wd.get('Others (harvested rainwater)', 0), withdrawal=wd.sum(), consumption=wd.sum() - dis,
                         intensity_per_t=round((wd.sum() - dis) / out_t, 3), discharge=dis,
                         discharge_third_treated=s[(s.flow == 'discharge') & (s.source_or_destination == 'Sent to third-parties')].kl.sum()))
    wsx = pd.DataFrame(rows).set_index('fy')
    lab = [('Water withdrawal: (i) Surface water', 'surface'), ('Water withdrawal: (ii) Groundwater', 'ground'), ('Water withdrawal: (iii) Third party water', 'third'),
           ('Water withdrawal: (iv) Seawater / desalinated water', 'sea'), ('Water withdrawal: (v) Others', 'others'), ('Total volume of water withdrawal (kL)', 'withdrawal'),
           ('Total volume of water consumption (kL)', 'consumption'), ('Water intensity per tonne of output at these plants (kL/t)', 'intensity_per_t'),
           ('Water discharge: sent to third-parties with secondary treatment (kL)', 'discharge_third_treated'), ('Total water discharged (kL)', 'discharge')]
    add('P6-L1', 'Water withdrawal, consumption and discharge in areas of water stress (in kL): Sanand (Gujarat) and Manesar (Haryana)',
        pd.DataFrame([[l, wsx.at[CY, k], wsx.at[PY_, k]] for l, k in lab], columns=['Parameter', CY, PY_]),
        note='Plants placed in high or extremely high baseline water stress by the company\'s screen with WRI Aqueduct (assumption to confirm on filing).')

    # Scope 3 screening (leadership 2)
    s3 = X['s3'].set_index('item'); fy = CY
    sup_cy = sp[sp.spend_category == 'Steel bars and billets']
    rec_share = (sup_cy[f'spend_{CY}'] * (sup_cy.recycled_content_pct > 50)).sum() / sup_cy[f'spend_{CY}'].sum()
    steel_t = s3.at['Steel bars and billets', 'quantity']; alu_t = s3.at['Aluminium alloy ingots (mostly secondary)', 'quantity']
    al = sp[sp.spend_category == 'Aluminium alloy ingots']; al_sec = (al[f'spend_{CY}'] * (al.recycled_content_pct > 50)).sum() / al[f'spend_{CY}'].sum()
    s3rows = [
        ('1 Purchased goods and services: steel', steel_t * (rec_share * F(X, 'S3_STEEL_RECYCLED') + (1 - rec_share) * F(X, 'S3_STEEL'))),
        ('1 Purchased goods and services: aluminium', alu_t * (al_sec * F(X, 'S3_ALU_SECONDARY') + (1 - al_sec) * F(X, 'S3_ALU_PRIMARY'))),
        ('1 Purchased goods and services: other (spend)', s3.at['Bought-out parts, consumables, packaging', 'quantity'] * 100 * F(X, 'S3_EEIO_GOODS')),
        ('2 Capital goods (spend)', s3.at['Plant, machinery and buildings', 'quantity'] * 100 * F(X, 'S3_EEIO_CAPEX')),
        ('3 Fuel- and energy-related activities', (gh[CY]['scope1'] + gh[CY]['scope2']) * F(X, 'S3_WTT')),
        ('4 Upstream transportation', s3.at['Inbound steel and parts by road', 'quantity'] * F(X, 'S3_ROAD') / 1000),
        ('5 Waste generated in operations', (wsd[CY]['Landfilling'] + wsd[CY]['Incineration']) * F(X, 'S3_WASTE_LANDFILL')),
        ('6 Business travel (spend)', s3.at['Air and rail travel', 'quantity'] * 100 * F(X, 'S3_EEIO_TRAVEL')),
        ('7 Employee commuting', s3.at['Company buses and own vehicles', 'quantity'] * F(X, 'S3_COMMUTE') / 1000),
        ('9 Downstream transportation', s3.at['Outbound finished parts by road (paid by customers)', 'quantity'] * F(X, 'S3_ROAD') / 1000),
    ]
    s3df = pd.DataFrame(s3rows, columns=['Category', 'tCO2e']); s3df['tCO2e'] = s3df.tCO2e.round(0)
    s3tot = s3df.tCO2e.sum()
    add('P6-L2', 'Scope 3 emissions and its intensity (screening estimate, FY2025-26 only)', pd.DataFrame([
        ['Total Scope 3 emissions (categories 1 to 7 and 9; screening)', 'tCO2e', round(s3tot, 0)],
        ['Total Scope 3 emissions per rupee of turnover', 'tCO2e per Rs crore of revenue from operations', round(s3tot / DEN[CY]['revenue_cr'], 2)],
        ['Total Scope 3 emission intensity in terms of physical output', 'tCO2e per tonne dispatched', round(s3tot / DEN[CY]['output_t'], 3)]],
        columns=['Parameter', 'Unit', CY]), breakdown=s3df, total=s3tot,
        note='GHG Protocol Corporate Value Chain (Scope 3) Standard (2011). Screening with assumed factors (data/factors.csv); categories 8, 10 to 15 are not relevant or not material for a tier-1 component maker leasing no assets. Not part of BRSR Core.')
    add('P6-L7', 'Percentage of value chain partners (by value of business done with such partners) that were assessed for environmental impacts',
        pd.DataFrame([['Value chain partners assessed for environmental impacts', vca['env']]], columns=['Parameter', '% (by value)']))

    # ------------------------------------------------------------- PRINCIPLE 8
    in8 = {}
    for fy in YEARS:
        s = inp; tot = s[f'spend_{fy}'].sum()
        in8[fy] = (pct(s[s.msme == 'Yes'][f'spend_{fy}'].sum(), tot, 1), pct(s[s.in_india == 'Yes'][f'spend_{fy}'].sum(), tot, 1))
    add('P8-E4', 'Percentage of input material (inputs to total inputs by value) sourced from suppliers', pd.DataFrame([
        ['Directly sourced from MSMEs / small producers', in8[CY][0], in8[PY_][0]],
        ['Directly from within India', in8[CY][1], in8[PY_][1]]], columns=['Parameter', CY, PY_]), core='7',
        note='Input material = goods bought for production (steel, aluminium, bought-out parts, tooling, consumables, packaging); services excluded.')
    lc = X['sites'].set_index('site_id').location_class; jc = {}
    for fy in YEARS:
        s = pyr[pyr.fy == fy].copy(); s['cls'] = s.site_id.map(lc); tot = s.annual_gross_wage_inr.sum()
        jc[fy] = {c: pct(s[s.cls == c].annual_gross_wage_inr.sum(), tot, 1) for c in ['Rural', 'Semi-urban', 'Urban', 'Metropolitan']}
    add('P8-E5', 'Job creation in smaller towns: disclose wages paid to persons employed (including employees or workers employed on a permanent or non-permanent / on contract basis) in the following locations, as % of total wage cost',
        pd.DataFrame([[c, jc[CY][c], jc[PY_][c]] for c in ['Rural', 'Semi-urban', 'Urban', 'Metropolitan']], columns=['Location', CY, PY_]), core='7',
        note='Locations classed by RBI population groups (rural, semi-urban, urban, metropolitan): Chakan, Sanand and Manesar semi-urban; Pithampur and Hosur urban; Pune office metropolitan (company classification).')
    cs = X['csr']
    asp = cs[cs.aspirational_district == 'Yes']
    add('P8-L2', 'CSR projects undertaken in designated aspirational districts as identified by government bodies', pd.DataFrame(
        [[i + 1, 'Haryana' if 'Nuh' in r.districts else 'Madhya Pradesh', r.districts, r.spend_cr] for i, r in enumerate(asp.itertuples())],
        columns=['S. No.', 'State', 'Aspirational district', 'Amount spent (Rs crore)']))
    ben = cs[cs.beneficiaries > 0].copy(); ben['% from vulnerable and marginalised groups'] = (ben.share_vulnerable * 100).round(0)
    add('P8-L6', 'Details of beneficiaries of CSR projects', ben[['project', 'beneficiaries', '% from vulnerable and marginalised groups']].rename(
        columns={'project': 'CSR project', 'beneficiaries': 'No. of persons benefited from CSR projects'}).reset_index(drop=True))

    # ------------------------------------------------------------- PRINCIPLE 9
    pl2 = X['prodl']; t2 = pl2['revenue_cr_FY2025-26'].sum()
    add('P9-E2', 'Turnover of products and / or services as a percentage of turnover from all products / services that carry information about',
        pd.DataFrame([['Environmental and social parameters relevant to the product', pct(pl2[pl2.pcf_or_epd_available == 'Yes']['revenue_cr_FY2025-26'].sum(), t2, 1)],
                      ['Safe and responsible usage', pct(pl2[pl2.safe_usage_info == 'Yes']['revenue_cr_FY2025-26'].sum(), t2, 1)],
                      ['Recycling and / or safe disposal', pct(pl2[pl2.recycling_disposal_info == 'Yes']['revenue_cr_FY2025-26'].sum(), t2, 1)]],
                     columns=['Item', 'As a percentage to total turnover']))
    rows = []
    for t, lab in [('Data privacy', 'Data privacy'), ('Advertising', 'Advertising'), ('Cyber-security', 'Cyber-security'),
                   ('Delivery of essential services', 'Delivery of essential services'), ('Restrictive trade practices', 'Restrictive trade practices'),
                   ('Unfair trade practices', 'Unfair trade practices'), ('Product quality (others)', 'Other (product quality)')]:
        row = [lab]
        for fy in YEARS:
            s = cm[(cm.fy == fy) & (cm.topic == t)]
            row += [len(s), int((s.status_at_year_end == 'Pending').sum()), 'Closed through 8D corrective action with the OEM' if len(s) else 'Nil']
        rows.append(row)
    add('P9-E3', 'Number of consumer complaints', pd.DataFrame(rows, columns=['Category', f'{CY} received', f'{CY} pending resolution at end of year', f'{CY} remarks',
                                                                         f'{PY_} received', f'{PY_} pending resolution at end of year', f'{PY_} remarks']))
    add('P9-E4', 'Details of instances of product recalls on account of safety issues', pd.DataFrame([
        ['Voluntary recalls', 1, 'One batch of steering knuckles (1,840 parts) recalled from an OEM line after a forging lap defect; no vehicles reached customers'],
        ['Forced recalls', 0, 'Nil']], columns=['Item', 'Number', 'Reasons for recall']))
    add('P9-E7', 'Data breaches', pd.DataFrame([
        ['a. Number of instances of data breaches', 0, 0],
        ['b. Percentage of data breaches involving personally identifiable information of customers', 0, 0],
        ['c. Impact, if any, of the data breaches', 'Nil', 'Nil']], columns=['Parameter', CY, PY_]), core='8')

    # ------------------------------------------------------------- BRSR CORE summary (Annexure 17A)
    core = [
        ['1', 'Green-house gas (GHG) footprint', 'Total Scope 1 emissions (tCO2e)', gh[CY]['scope1'], gh[PY_]['scope1']],
        ['1', 'Green-house gas (GHG) footprint', 'Total Scope 2 emissions (tCO2e)', gh[CY]['scope2'], gh[PY_]['scope2']],
        ['1', 'Green-house gas (GHG) footprint', 'Scope 1 and 2 intensity (tCO2e per Rs crore of revenue)', gh[CY]['int_per_crore'], gh[PY_]['int_per_crore']],
        ['1', 'Green-house gas (GHG) footprint', 'Scope 1 and 2 intensity (tCO2e per US$ million PPP)', gh[CY]['int_per_usd_ppp_mn'], gh[PY_]['int_per_usd_ppp_mn']],
        ['1', 'Green-house gas (GHG) footprint', 'Scope 1 and 2 intensity (tCO2e per tonne dispatched)', gh[CY]['int_per_t'], gh[PY_]['int_per_t']],
        ['2', 'Water footprint', 'Total water consumption (kL)', wa[CY]['consumption'], wa[PY_]['consumption']],
        ['2', 'Water footprint', 'Water consumption intensity (kL per Rs crore of revenue)', wa[CY]['int_per_crore'], wa[PY_]['int_per_crore']],
        ['2', 'Water footprint', 'Water consumption intensity (kL per US$ million PPP)', wa[CY]['int_per_usd_ppp_mn'], wa[PY_]['int_per_usd_ppp_mn']],
        ['2', 'Water footprint', 'Water consumption intensity (kL per tonne dispatched)', wa[CY]['int_per_t'], wa[PY_]['int_per_t']],
        ['2', 'Water footprint', 'Water discharge, all to third parties (kL)', wa[CY]['discharge'], wa[PY_]['discharge']],
        ['3', 'Energy footprint', 'Total energy consumed (GJ)', en[CY]['total'], en[PY_]['total']],
        ['3', 'Energy footprint', '% of energy consumed from renewable sources', en[CY]['ren_share'], en[PY_]['ren_share']],
        ['3', 'Energy footprint', 'Energy intensity (GJ per Rs crore of revenue)', en[CY]['int_per_crore'], en[PY_]['int_per_crore']],
        ['3', 'Energy footprint', 'Energy intensity (GJ per US$ million PPP)', en[CY]['int_per_usd_ppp_mn'], en[PY_]['int_per_usd_ppp_mn']],
        ['3', 'Energy footprint', 'Energy intensity (GJ per tonne dispatched)', en[CY]['int_per_t'], en[PY_]['int_per_t']],
        ['4', 'Embracing circularity', 'Plastic waste generated (t)', wsd[CY]['A'], wsd[PY_]['A']],
        ['4', 'Embracing circularity', 'Total waste generated (t)', wsd[CY]['total'], wsd[PY_]['total']],
        ['4', 'Embracing circularity', 'Waste intensity (t per Rs crore of revenue)', wsd[CY]['int_per_crore'], wsd[PY_]['int_per_crore']],
        ['4', 'Embracing circularity', 'Waste intensity (t per US$ million PPP)', wsd[CY]['int_per_usd_ppp_mn'], wsd[PY_]['int_per_usd_ppp_mn']],
        ['4', 'Embracing circularity', 'Waste intensity (t per tonne dispatched)', wsd[CY]['int_per_t'], wsd[PY_]['int_per_t']],
        ['4', 'Embracing circularity', 'Waste recovered (t)', wsd[CY]['recovered'], wsd[PY_]['recovered']],
        ['4', 'Embracing circularity', 'Waste disposed (t)', wsd[CY]['disposed'], wsd[PY_]['disposed']],
        ['5', 'Enhancing employee wellbeing and safety', 'Spending on well-being as % of total revenue', wbc[CY][1], wbc[PY_][1]],
        ['5', 'Enhancing employee wellbeing and safety', 'LTIFR, employees (per million person-hours)', saf_d[(CY, 'Employees')]['ltifr'], saf_d[(PY_, 'Employees')]['ltifr']],
        ['5', 'Enhancing employee wellbeing and safety', 'LTIFR, workers (per million person-hours)', saf_d[(CY, 'Workers')]['ltifr'], saf_d[(PY_, 'Workers')]['ltifr']],
        ['5', 'Enhancing employee wellbeing and safety', 'Fatalities (employees and workers)', saf_d[(CY, 'Employees')]['fatalities'] + saf_d[(CY, 'Workers')]['fatalities'], saf_d[(PY_, 'Employees')]['fatalities'] + saf_d[(PY_, 'Workers')]['fatalities']],
        ['5', 'Enhancing employee wellbeing and safety', 'High-consequence injuries excluding fatalities', saf_d[(CY, 'Employees')]['high_consequence'] + saf_d[(CY, 'Workers')]['high_consequence'], saf_d[(PY_, 'Employees')]['high_consequence'] + saf_d[(PY_, 'Workers')]['high_consequence']],
        ['6', 'Enabling gender diversity in business', 'Gross wages paid to females as % of total wages', gw[CY], gw[PY_]],
        ['6', 'Enabling gender diversity in business', 'POSH complaints reported', posh[0][0], posh[1][0]],
        ['6', 'Enabling gender diversity in business', 'POSH complaints as % of female employees and workers', posh[0][1], posh[1][1]],
        ['6', 'Enabling gender diversity in business', 'POSH complaints upheld', posh[0][2], posh[1][2]],
        ['7', 'Enabling inclusive development', 'Input material from MSMEs / small producers (%)', in8[CY][0], in8[PY_][0]],
        ['7', 'Enabling inclusive development', 'Input material from within India (%)', in8[CY][1], in8[PY_][1]],
        ['7', 'Enabling inclusive development', 'Wages in smaller towns: rural + semi-urban (% of total wages)', round(jc[CY]['Rural'] + jc[CY]['Semi-urban'], 1), round(jc[PY_]['Rural'] + jc[PY_]['Semi-urban'], 1)],
        ['8', 'Fairness in engaging with customers and suppliers', 'Data breaches involving customer personal data (%)', 0, 0],
        ['8', 'Fairness in engaging with customers and suppliers', 'Number of days of accounts payable', dp[CY][0], dp[PY_][0]],
        ['9', 'Open-ness of business', 'Purchases from trading houses (% of total purchases)', op[CY][0], op[PY_][0]],
        ['9', 'Open-ness of business', 'Sales to dealers / distributors (% of total sales)', op[CY][3], op[PY_][3]],
        ['9', 'Open-ness of business', 'Purchases with related parties (% of total purchases)', op[CY][6], op[PY_][6]],
        ['9', 'Open-ness of business', 'Sales to related parties (% of total sales)', op[CY][7], op[PY_][7]],
    ]
    cdf = pd.DataFrame(core, columns=['Attribute no.', 'Attribute', 'Parameter', CY, PY_])
    for c in [CY, PY_]:
        cdf[c] = cdf[c].apply(lambda v: round(float(v), 4) if abs(float(v)) < 10 else round(float(v), 1))
    add('CORE', 'BRSR Core: key performance indicators (Annexure 17A)', cdf)

    R['_meta'] = Result('_meta', 'meta', extra=dict(den=DEN, en=en, gh=gh, wa=wa, wsd=wsd, saf=saf_d, op=op, dp=dp, gw=gw, posh=posh,
                                                    in8=in8, jc=jc, vca=vca, s3=s3df, s3tot=s3tot, wbc=wbc, rd=rd, cx=cx, rec=rec,
                                                    ghg_site=ghg_by_site(X), airt=airt, csr_ob=csr_ob))
    if write:
        export(R)
    return R


def export(R):
    os.makedirs(OUT, exist_ok=True)
    long = []
    for q, r in R.items():
        if q == '_meta' or r.df is None:
            continue
        df = r.df
        label_cols = [c for c in df.columns if df[c].dtype == object and not str(c).startswith('FY')][:3] or [df.columns[0]]
        for _, row in df.iterrows():
            lab = ' | '.join(str(row[c]) for c in label_cols)
            for c in df.columns:
                if c in label_cols:
                    continue
                long.append(dict(question=q, title=r.title, row=lab, column=c, value=row[c], brsr_core_attribute=r.core))
    pd.DataFrame(long).to_csv(os.path.join(OUT, 'data_points.csv'), index=False)
    R['CORE'].df.to_csv(os.path.join(OUT, 'brsr_core_kpis.csv'), index=False)
    R['_meta'].extra['s3'].to_csv(os.path.join(OUT, 'scope3_screening.csv'), index=False)
    print(f"{len(long):,} data points written to outputs/data_points.csv from {len(R) - 1} tables")


if __name__ == '__main__':
    R = run()
    print(R['CORE'].df.to_string())
