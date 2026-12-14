"""Charts for the BRSR drafting kit. Run: python charts.py"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import brsr_kit as bk

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'outputs')
GREEN, GOLD, BLUE, RUST, GREY = '#1f6f4a', '#e0a21b', '#5b8fb9', '#b5523b', '#8c8c8c'
RAG = {'Red': '#b5523b', 'Amber': '#e0a21b', 'Green': '#1f6f4a'}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 13, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': GREY, 'axes.grid': True,
    'grid.color': '#e6e6e6', 'axes.axisbelow': True, 'figure.dpi': 160, 'savefig.bbox': 'tight',
    'legend.frameon': False,
})


def fig_intensities(rec):
    """Reported vs recomputed FY2025-26 intensities, as reported / recomputed."""
    d = rec[rec['year'] == 'FY2025-26'].copy()
    label = {'REV': 'per INR mn', 'PPP': 'per US$ mn PPP', 'OUT': 'per MT output'}
    d['name'] = d['metric'] + ' ' + d['basis'].map(label)
    d['ratio'] = d['reported'] / d['recomputed']
    d = d.sort_values('ratio')
    fig, ax = plt.subplots(figsize=(9, 5.2))
    cols = [GREEN if s == 'Matches' else RUST for s in d['status']]
    ax.barh(d['name'], d['ratio'], color=cols)
    ax.set_xscale('log')
    ax.axvline(1, color='black', lw=1)
    ax.set_xlabel('Reported value / recomputed value (log scale, 1 = matches)')
    ax.set_title('FY2025-26 intensity ratios: reported against the ISF method')
    for y, (r, s) in enumerate(zip(d['ratio'], d['status'])):
        ax.text(r * 1.15, y, f'{r:,.3g}x', va='center', ha='left', fontsize=9)
    ax.set_xlim(0.001, 40)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=GREEN), plt.Rectangle((0, 0), 1, 1, color=RUST)],
              labels=['Within 2% tolerance', 'Finding'], loc='lower right')
    p = os.path.join(OUT, 'fig1_intensity_check.png'); fig.savefig(p); plt.close(fig); return p


def fig_swings(yoy):
    d = yoy.copy().sort_values('change_pct')
    d['label'] = d['kpi'].str.replace(r'\s*\([A-H]\)', '', regex=True)
    d.loc[d['unit'] == 'percentage points', 'label'] += ' (pp)'
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.barh(d['label'], d['change_pct'], color=[RUST if v < 0 else BLUE for v in d['change_pct']])
    ax.axvline(0, color='black', lw=1)
    ax.set_xlabel('Change FY2024-25 to FY2025-26 (% or percentage points)')
    ax.set_title('Headline figures that need a note: 25% or more, or 5 points for shares')
    for y, v in enumerate(d['change_pct']):
        ax.text(v + (2 if v >= 0 else -2), y, f'{v:+.1f}', va='center', ha='left' if v >= 0 else 'right', fontsize=9)
    ax.set_xlim(-130, 165)
    p = os.path.join(OUT, 'fig2_yoy_swings.png'); fig.savefig(p); plt.close(fig); return p


def fig_energy_ghg(rep):
    ids = [('EN_NR_FUEL', 'Fuel (non-renewable)'), ('EN_NR_EL', 'Grid electricity (non-renewable)'), ('EN_NR_OTH', 'Other non-renewable'),
           ('EN_RE_TOT', 'Renewable energy')]
    ids = [(k, n) for k, n in ids if k in rep.index]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))
    yrs = ['FY2024-25', 'FY2025-26']
    bottom = [0, 0]
    for (k, n), c in zip(ids, [RUST, BLUE, GREY, GREEN]):
        v = [rep.loc[k, 'fy2024_25'] / 1e6, rep.loc[k, 'fy2025_26'] / 1e6]
        a1.bar(yrs, v, bottom=bottom, color=c, label=n); bottom = [b + x for b, x in zip(bottom, v)]
    a1.set_ylabel('Million GJ'); a1.set_title('Energy by source'); a1.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=2)
    a1.set_ylim(0, 11)
    s1 = [rep.loc['GHG_S1', 'fy2024_25'] / 1e3, rep.loc['GHG_S1', 'fy2025_26'] / 1e3]
    s2 = [rep.loc['GHG_S2', 'fy2024_25'] / 1e3, rep.loc['GHG_S2', 'fy2025_26'] / 1e3]
    a2.bar(yrs, s1, color=RUST, label='Scope 1'); a2.bar(yrs, s2, bottom=s1, color=BLUE, label='Scope 2')
    for i in range(2):
        a2.text(i, s1[i] + s2[i] + 10, f'{s1[i] + s2[i]:,.0f}', ha='center', fontsize=9)
    a2.set_ylabel('Thousand tCO2e'); a2.set_title('Scope 1 and 2 emissions'); a2.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=2)
    a2.set_ylim(0, 900)
    fig.suptitle('Less fuel, more grid power: Scope 1 down 38%, Scope 2 up 55%', fontweight='bold', y=1.03)
    p = os.path.join(OUT, 'fig3_energy_emissions.png'); fig.savefig(p); plt.close(fig); return p


def fig_value_chain(vc):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, side, title in zip(axes, ['upstream', 'downstream'], ['Suppliers (share of purchases)', 'Customers (share of sales)']):
        d = vc[vc['type'] == side].sort_values('share_pct', ascending=False).reset_index(drop=True)
        d['cum'] = d['share_pct'].cumsum()
        elig = d['share_pct'] >= 2
        cum_elig = d.loc[elig, 'share_pct'].sum()
        inset = elig & ((cum_elig <= 75) | (d['cum'] - d['share_pct'] < 75))
        ax.bar(d.index + 1, d['share_pct'], color=[GREEN if s else '#c9d6ce' for s in inset])
        ax2 = ax.twinx(); ax2.plot(d.index + 1, d['cum'], color=GOLD, lw=2); ax2.set_ylim(0, 105)
        ax2.axhline(75, color=GOLD, ls='--', lw=1); ax2.grid(False); ax2.set_ylabel('Cumulative %')
        ax.axhline(2, color=RUST, ls=':', lw=1)
        ax.set_title(f'{title}: {int(inset.sum())} to disclose'); ax.set_xlabel('Partner rank'); ax.set_ylabel('Share %')
    fig.suptitle('Value chain screen: 2% per partner, 75% coverage cap (illustrative partners)', fontweight='bold', y=1.03)
    fig.tight_layout()
    p = os.path.join(OUT, 'fig4_value_chain.png'); fig.savefig(p); plt.close(fig); return p


def fig_readiness(rd):
    d = rd.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    parts = [('intensity_findings', 'Intensity findings', RUST), ('total_check_issues', 'Totals not adding up', '#7a6fb0'),
             ('swings_to_explain', 'Swings to explain', GOLD), ('missing_values', 'Missing values', GREY)]
    left = [0] * len(d)
    for col, n, c in parts:
        ax.barh(d['attribute'], d[col], left=left, color=c, label=n)
        left = [a + b for a, b in zip(left, d[col])]
    for y, (l, r) in enumerate(zip(left, d['rating'])):
        ax.text(l + 0.15, y, r, va='center', fontsize=10, fontweight='bold', color=RAG[r])
    ax.set_xlim(0, 10); ax.set_xlabel('Number of issues')
    ax.set_title('Assurance readiness by BRSR Core attribute, FY2025-26')
    ax.legend(fontsize=8, loc='lower right')
    p = os.path.join(OUT, 'fig5_readiness.png'); fig.savefig(p); plt.close(fig); return p


def make_all():
    res = bk.run(write=True)
    rep, fin, asm, vc = bk.load()
    return [fig_intensities(res['recompute']), fig_swings(res['swings']), fig_energy_ghg(rep),
            fig_value_chain(vc), fig_readiness(res['readiness'])]


if __name__ == '__main__':
    for p in make_all():
        print(p)
