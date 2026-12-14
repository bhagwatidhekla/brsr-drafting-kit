"""BRSR drafting kit: BRSR Core recompute engine, quality checks and value chain screen.

Takes a company's reported BRSR Core values, recomputes every intensity ratio the way
SEBI and the Industry Standards Forum (ISF) define it, checks every total, flags large
year-on-year swings, and screens value chain partners under the SEBI 2% and 75% rules.

Standards:
- SEBI Master Circular for compliance with the LODR Regulations,
  HO/49/14/14(7)2025-CFD-POD2/I/3762/2026 dated 30 January 2026, Section IV-B
  (BRSR format Annexure 16, guidance Annexure 17, BRSR Core Annexure 17A, value chain paras 3.1 to 3.6)
- SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177 dated 20 December 2024 and the
  ISF Industry Standards Note on BRSR Core (PPP method, revenue definition, water consumption)
- SEBI circular SEBI/HO/CFD/CFD-PoD-1/P/CIR/2025/42 dated 28 March 2025

Worked example: Atul Ltd standalone, FY2025-26 BRSR (public). Run:  python brsr_kit.py
"""
import os
import json
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'outputs')
YEARS = ['fy2025_26', 'fy2024_25']
YEAR_LABEL = {'fy2025_26': 'FY2025-26', 'fy2024_25': 'FY2024-25'}

# Which reported figure each intensity should be built from (ISF note: water uses consumption)
INTENSITIES = {
    'GHG': ('GHG_S12', {'REV': 'GHG_INT_REV', 'PPP': 'GHG_INT_PPP', 'OUT': 'GHG_INT_OUT'}),
    'Water': ('WAT_CONS', {'REV': 'WAT_INT_REV', 'PPP': 'WAT_INT_PPP', 'OUT': 'WAT_INT_OUT'}),
    'Energy': ('EN_TOT', {'REV': 'EN_INT_REV', 'PPP': 'EN_INT_PPP', 'OUT': 'EN_INT_OUT'}),
    'Waste': ('WST_TOT', {'REV': 'WST_INT_REV', 'PPP': 'WST_INT_PPP', 'OUT': 'WST_INT_OUT'}),
}

# Totals the BRSR format builds from parts: (check id, total kpi, [parts], sign of parts)
SUM_CHECKS = [
    ('S1', 'Scope 1 + Scope 2 = total', 'GHG_S12', ['GHG_S1', 'GHG_S2']),
    ('S2', 'Renewable parts = renewable total', 'EN_RE_TOT', ['EN_RE_EL']),
    ('S3', 'Non-renewable parts = non-renewable total', 'EN_NR_TOT', ['EN_NR_EL', 'EN_NR_FUEL', 'EN_NR_OTH']),
    ('S4', 'Renewable + non-renewable = total energy', 'EN_TOT', ['EN_RE_TOT', 'EN_NR_TOT']),
    ('S5', 'Withdrawal sources = total withdrawal', 'WAT_WD', ['WAT_SURF', 'WAT_GND', 'WAT_3P', 'WAT_SEA', 'WAT_OTH']),
    ('S6', 'Waste categories A to H = total waste', 'WST_TOT',
     ['WST_PL', 'WST_E', 'WST_BIO', 'WST_CD', 'WST_BAT', 'WST_RAD', 'WST_HAZ', 'WST_NONHAZ']),
    ('S7', 'Recycled + reused + other = total recovered', 'WST_RCV', ['WST_REC', 'WST_REU', 'WST_ORO']),
    ('S8', 'Incinerated + landfilled + other = total disposed', 'WST_DSP', ['WST_INC', 'WST_LF', 'WST_ODO']),
    ('S9', 'Wages by location add to 100%', None, ['ID_RURAL', 'ID_SEMI', 'ID_URBAN', 'ID_METRO']),
]


def load(data_dir=DATA):
    rep = pd.read_csv(os.path.join(data_dir, 'brsr_core_reported.csv')).set_index('kpi_id')
    fin = pd.read_csv(os.path.join(data_dir, 'financials.csv')).set_index('item')
    asm = pd.read_csv(os.path.join(data_dir, 'assumptions.csv')).set_index('id')
    vc = pd.read_csv(os.path.join(data_dir, 'value_chain_partners_illustrative.csv'))
    return rep, fin, asm, vc


def denominators(fin, asm):
    ppp = float(asm.loc['A1', 'value'])
    out = {'fy2025_26': float(asm.loc['A2', 'value']), 'fy2024_25': float(asm.loc['A3', 'value'])}
    d = {}
    for y in YEARS:
        rev_mn = float(fin.loc['revenue_from_operations', y]) * 10  # INR cr -> INR mn
        d[y] = {'REV': rev_mn, 'PPP': rev_mn / ppp, 'OUT': out[y]}
    return d, ppp


def recompute(rep, fin, asm):
    """Recompute every BRSR Core intensity the ISF way and compare with the reported figure."""
    den, ppp = denominators(fin, asm)
    tol = float(asm.loc['A4', 'value'])
    rows = []
    for metric, (num_id, ids) in INTENSITIES.items():
        for basis, kid in ids.items():
            for y in YEARS:
                num = float(rep.loc[num_id, y])
                reported = float(rep.loc[kid, y])
                recomputed = num / den[y][basis]
                var = (reported / recomputed - 1) * 100
                implied_den = num / reported if reported else None
                # what numerator the company seems to have used: try withdrawal for water
                status = 'Matches' if abs(var) <= tol else 'Finding'
                rows.append({
                    'kpi_id': kid, 'metric': metric, 'basis': basis, 'year': YEAR_LABEL[y],
                    'numerator_kpi': num_id, 'numerator': num, 'denominator': den[y][basis],
                    'reported': reported, 'recomputed': round(recomputed, 4),
                    'variance_pct': round(var, 1), 'implied_denominator': round(implied_den, 1),
                    'status': status,
                })
    df = pd.DataFrame(rows)
    df['diagnosis'] = df.apply(lambda r: diagnose(r, rep, fin, den, ppp), axis=1)
    return df


def diagnose(r, rep, fin, den, ppp):
    """Explain a variance by testing the usual BRSR mistakes."""
    if r['status'] == 'Matches':
        return 'Reported figure reproduces within tolerance.'
    y = [k for k, v in YEAR_LABEL.items() if v == r['year']][0]
    other = [k for k in YEARS if k != y][0]
    num, rep_v = r['numerator'], r['reported']
    tests = []
    if r['basis'] == 'PPP':
        rev_id = r['kpi_id'].replace('_PPP', '_REV')
        used = float(rep.loc[rev_id, y]) / rep_v
        if 15 < used < 30:
            return (f'Reported value is the reported per-rupee ratio divided by {used:.2f}. Under the ISF method '
                    'revenue is divided by the PPP factor, so the per-rupee ratio should be multiplied by it.')
    if r['metric'] == 'Water':
        wd = float(rep.loc['WAT_WD', y])
        if abs(rep_v / (wd / den[y][r['basis']] if r['basis'] != 'PPP' else wd / den[y]['PPP']) - 1) < 0.02:
            tests.append('uses total withdrawal, not consumption')
    # previous year's denominator
    if r['basis'] in ('REV', 'OUT'):
        prev = num / den[other][r['basis']]
        if abs(rep_v / prev - 1) < 0.01:
            tests.append(f"is divided by the {YEAR_LABEL[other]} denominator")
    if r['basis'] == 'REV' and not tests:
        tests.append(f"implies revenue of INR {r['implied_denominator']:,.0f} mn, "
                     f"{(r['implied_denominator'] / den[y]['REV'] - 1) * 100:+.1f}% against revenue from operations")
    if r['basis'] == 'OUT' and not tests:
        tests.append(f"implies output of {r['implied_denominator']:,.0f} MT")
    return 'Reported ratio ' + ' and '.join(tests) + '.' if tests else 'Cause not found; ask the company.'


def sum_checks(rep):
    rows = []
    for cid, name, total, parts in SUM_CHECKS:
        for y in YEARS:
            s = sum(float(rep.loc[p, y]) for p in parts)
            t = 100.0 if total is None else float(rep.loc[total, y])
            diff = s - t
            ok = abs(diff) <= max(2.0, abs(t) * 0.0005) if total else abs(diff) <= 0.05
            rows.append({'check': cid, 'name': name, 'year': YEAR_LABEL[y], 'sum_of_parts': round(s, 3),
                         'reported_total': t, 'difference': round(diff, 3), 'result': 'Pass' if ok else 'Fail'})
    # balances that are not simple sums
    for y in YEARS:
        cons = float(rep.loc['WAT_WD', y]) - float(rep.loc['WAT_DIS', y])
        diff = cons - float(rep.loc['WAT_CONS', y])
        rows.append({'check': 'B1', 'name': 'Withdrawal - discharge = consumption', 'year': YEAR_LABEL[y],
                     'sum_of_parts': cons, 'reported_total': float(rep.loc['WAT_CONS', y]),
                     'difference': round(diff, 3), 'result': 'Pass' if abs(diff) <= 2 else 'Fail'})
        handled = float(rep.loc['WST_RCV', y]) + float(rep.loc['WST_DSP', y])
        gen = float(rep.loc['WST_TOT', y])
        diff = handled - gen
        rows.append({'check': 'B2', 'name': 'Recovered + disposed <= generated (no stock released)', 'year': YEAR_LABEL[y],
                     'sum_of_parts': round(handled, 2), 'reported_total': gen, 'difference': round(diff, 2),
                     'result': 'Pass' if diff <= 0.5 else 'Explain'})
    return pd.DataFrame(rows)


HEADLINE = ['GHG_S1', 'GHG_S2', 'GHG_S12', 'EN_TOT', 'EN_RE_TOT', 'EN_NR_EL', 'EN_NR_FUEL', 'WAT_WD',
            'WAT_CONS', 'WAT_DIS', 'WST_TOT', 'WST_HAZ', 'WST_NONHAZ', 'WST_RCV', 'WST_DSP', 'WB_SPEND',
            'WB_FAT', 'FC_DPO', 'ID_MSME', 'GD_WAGES']


def yoy(rep, threshold):
    """Year-on-year swings in the headline BRSR Core figures that an assurer will ask about."""
    rows = []
    for kid in HEADLINE:
        r = rep.loc[kid]
        a, b = r['fy2025_26'], r['fy2024_25']
        if pd.isna(a) or pd.isna(b) or b == 0:
            continue
        ch = (a / b - 1) * 100
        if abs(ch) >= threshold:
            rows.append({'kpi_id': kid, 'kpi': r['kpi'], 'unit': r['unit'], 'FY2024-25': b, 'FY2025-26': a,
                         'change_pct': round(ch, 1)})
    # percentage-point swings in share KPIs
    for kid in ['OB_TH_TOP10', 'OB_RPT_P', 'OB_RPT_I']:
        a, b = rep.loc[kid, 'fy2025_26'], rep.loc[kid, 'fy2024_25']
        if abs(a - b) >= 5:
            rows.append({'kpi_id': kid, 'kpi': rep.loc[kid, 'kpi'], 'unit': 'percentage points',
                         'FY2024-25': b, 'FY2025-26': a, 'change_pct': round(a - b, 1)})
    return pd.DataFrame(rows).sort_values('change_pct', key=abs, ascending=False)


def value_chain_screen(vc, threshold=2.0, coverage_cap=75.0):
    """SEBI Master Circular Section IV-B para 3.1: partners each >= 2% of purchases (upstream) or
    sales (downstream); the entity may limit disclosure to partners that together cover 75%."""
    out, summ = [], []
    for side in ['upstream', 'downstream']:
        d = vc[vc['type'] == side].sort_values('share_pct', ascending=False).copy()
        d['cum_pct'] = d['share_pct'].cumsum().round(2)
        d['above_2pct'] = d['share_pct'] >= threshold
        eligible = d[d['above_2pct']]
        cov_all = eligible['share_pct'].sum()
        if cov_all > coverage_cap:
            n_cap = int((eligible['cum_pct'] < coverage_cap).sum()) + 1
        else:
            n_cap = len(eligible)
        d['in_disclosure'] = False
        d.loc[eligible.index[:n_cap], 'in_disclosure'] = True
        summ.append({'side': side, 'partners_total': len(d), 'partners_2pct_or_more': len(eligible),
                     'coverage_of_2pct_partners': round(cov_all, 1), 'partners_to_disclose': n_cap,
                     'coverage_disclosed': round(d[d['in_disclosure']]['share_pct'].sum(), 1),
                     'cap_binds': cov_all > coverage_cap,
                     'related_parties_in_set': int(((d['related_party'] == 'yes') & d['in_disclosure']).sum())})
        out.append(d)
    return pd.concat(out), pd.DataFrame(summ)


def readiness(rec, checks, swings, rep):
    """Simple assurance readiness rating per BRSR Core attribute."""
    attrs = rep['attribute'].unique()
    m = {'GHG': '1 GHG footprint', 'Water': '2 Water footprint', 'Energy': '3 Energy footprint',
         'Waste': '4 Circularity'}
    rows = []
    for a in attrs:
        f_int = int(((rec['status'] == 'Finding') & (rec['metric'].map(m) == a) & (rec['year'] == 'FY2025-26')).sum())
        ids = rep[rep['attribute'] == a].index
        f_sw = int(swings['kpi_id'].isin(ids).sum())
        chk_ids = {'1 GHG footprint': ['S1'], '2 Water footprint': ['S5', 'B1'],
                   '3 Energy footprint': ['S2', 'S3', 'S4'], '4 Circularity': ['S6', 'S7', 'S8', 'B2'],
                   '7 Inclusive development': ['S9']}.get(a, [])
        c = checks[(checks['check'].isin(chk_ids)) & (checks['year'] == 'FY2025-26')]
        f_chk = int((c['result'] != 'Pass').sum())
        gaps = int(rep[rep['attribute'] == a][['fy2025_26', 'fy2024_25']].isna().sum().sum())
        score = f_int * 2 + f_chk * 2 + f_sw + gaps
        # Red: a method error or a total that does not add up. Amber: swings or gaps to explain.
        rag = 'Red' if (f_int or f_chk) else ('Amber' if (f_sw or gaps) else 'Green')
        rows.append({'attribute': a, 'intensity_findings': f_int, 'total_check_issues': f_chk,
                     'swings_to_explain': f_sw, 'missing_values': gaps, 'score': score, 'rating': rag})
    return pd.DataFrame(rows)


def run(write=True):
    rep, fin, asm, vc = load()
    rec = recompute(rep, fin, asm)
    chk = sum_checks(rep)
    sw = yoy(rep, float(asm.loc['A5', 'value']))
    vcd, vcs = value_chain_screen(vc)
    rd = readiness(rec, chk, sw, rep)
    res = {'recompute': rec, 'checks': chk, 'swings': sw, 'vc_detail': vcd, 'vc_summary': vcs, 'readiness': rd}
    if write:
        os.makedirs(OUT, exist_ok=True)
        rec.to_csv(os.path.join(OUT, 'intensity_recompute.csv'), index=False)
        chk.to_csv(os.path.join(OUT, 'total_checks.csv'), index=False)
        sw.to_csv(os.path.join(OUT, 'yoy_swings.csv'), index=False)
        vcd.to_csv(os.path.join(OUT, 'value_chain_screen.csv'), index=False)
        vcs.to_csv(os.path.join(OUT, 'value_chain_summary.csv'), index=False)
        rd.to_csv(os.path.join(OUT, 'assurance_readiness.csv'), index=False)
    return res


def headline(res):
    rec, chk = res['recompute'], res['checks']
    cur = rec[rec['year'] == 'FY2025-26']
    return {
        'intensities_tested': int(len(rec)),
        'intensities_matching': int((rec['status'] == 'Matches').sum()),
        'fy26_findings': int((cur['status'] == 'Finding').sum()),
        'total_checks': int(len(chk)), 'total_checks_pass': int((chk['result'] == 'Pass').sum()),
        'swings': int(len(res['swings'])),
    }


if __name__ == '__main__':
    r = run()
    print(json.dumps(headline(r), indent=1))
    pd.set_option('display.width', 200, 'display.max_columns', 20, 'display.max_colwidth', 90)
    print(r['recompute'][['kpi_id', 'year', 'reported', 'recomputed', 'variance_pct', 'status', 'diagnosis']])
    print(r['checks'])
    print(r['swings'])
    print(r['vc_summary'])
    print(r['readiness'])
