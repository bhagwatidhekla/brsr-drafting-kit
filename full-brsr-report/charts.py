"""Charts for the Trivenika BRSR (fictional). Every value comes from brsr_full.run().
Run: python charts.py  -> outputs/fig*.png
"""
import os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '_tools'))
import kit  # noqa: E402
import brsr_full as B  # noqa: E402

OUT = os.path.join(HERE, 'outputs')
CY, PY_ = B.CY, B.PY_
G, GOLD, BLUE, RUST, GREY = '#1f6f4a', '#e0a21b', '#5b8fb9', '#b5523b', '#8c8c8c'


def make_all(R=None):
    plt = kit.chart_style()
    R = R or B.run(write=False); m = R['_meta'].extra; X = B.load()
    paths = []

    def save(fig, name):
        p = os.path.join(OUT, name); fig.savefig(p); plt.close(fig); paths.append(p)

    # 1. GHG by scope and intensity per tonne
    gh = m['gh']; yrs = [PY_, CY]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x = np.arange(2); s1 = [gh[y]['scope1'] for y in yrs]; s2 = [gh[y]['scope2'] for y in yrs]
    ax.bar(x, s1, 0.5, label='Scope 1', color=G); ax.bar(x, s2, 0.5, bottom=s1, label='Scope 2 (grid)', color=GOLD)
    for i in range(2):
        ax.text(x[i], s1[i] + s2[i] + 2500, f'{s1[i] + s2[i]:,.0f} t\n{gh[yrs[i]]["int_per_t"]:.3f} t per tonne', ha='center', fontsize=10)
    ax.set_xticks(x, yrs); ax.set_ylabel('tCO2e'); ax.set_ylim(0, (s1[1] + s2[1]) * 1.25)
    ax.yaxis.set_major_formatter(lambda v, _: f'{v:,.0f}')
    chg = (gh[CY]['total'] / gh[PY_]['total'] - 1) * 100; og = (m['den'][CY]['output_t'] / m['den'][PY_]['output_t'] - 1) * 100
    ax.set_title(f'Scope 1 and 2 emissions fell {abs(chg):.1f}% while output grew {og:.1f}%'); ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=2)
    save(fig, 'fig1_ghg.png')

    # 2. Energy by source, FY2025-26
    e = B.energy_table(X); s = e[e.fy == CY].groupby('source').gj.sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    cols = [G if 'solar' in k.lower() or 'open access' in k.lower() or 'wind' in k.lower() else GREY for k in s.index]
    ax.barh(s.index, s.values / 1000, color=cols)
    for i, v in enumerate(s.values):
        ax.text(v / 1000 + 8, i, f'{v / s.sum() * 100:.1f}%', va='center', fontsize=10)
    ax.set_xlabel('Thousand GJ'); ax.set_title(f'Energy by source, {CY}: {m["en"][CY]["ren_share"]}% renewable')
    ax.set_xlim(0, s.max() / 1000 * 1.18)
    save(fig, 'fig2_energy_mix.png')

    # 3. Workforce at year end by category and gender
    a = R['A-20a'].df; a = a[~a.Particulars.str.startswith('Total')]
    lab = ['Permanent\nemployees', 'Other than\npermanent\nemployees', 'Permanent\nworkers', 'Other than\npermanent\nworkers']
    fig, ax = plt.subplots(figsize=(8, 4.6))
    mv, fv = a['Male No. (B)'].values, a['Female No. (C)'].values
    ax.bar(lab, mv, 0.55, label='Male', color=BLUE); ax.bar(lab, fv, 0.55, bottom=mv, label='Female', color=GOLD)
    for i in range(4):
        ax.text(i, mv[i] + fv[i] + 60, f'{mv[i] + fv[i]:,}\n{fv[i] / (mv[i] + fv[i]) * 100:.1f}% women', ha='center', fontsize=9.5)
    ax.set_ylim(0, (mv + fv).max() * 1.25); ax.set_ylabel('People at 31 March 2026')
    ax.set_title(f'{int((mv + fv).sum()):,} people, {fv.sum() / (mv + fv).sum() * 100:.1f}% women'); ax.legend(loc='upper left')
    save(fig, 'fig3_workforce.png')

    # 4. Safety: LTIFR employees and workers
    saf = m['saf']
    fig, ax = plt.subplots(figsize=(8, 4.6)); w = 0.35; x = np.arange(2)
    for j, (g, c) in enumerate([('Employees', BLUE), ('Workers', RUST)]):
        v = [saf[(y, g)]['ltifr'] for y in yrs]
        ax.bar(x + (j - 0.5) * w, v, w, label=g, color=c)
        for i in range(2):
            ax.text(x[i] + (j - 0.5) * w, v[i] + 0.02, f'{v[i]:.2f}', ha='center', fontsize=10)
    ax.set_xticks(x, yrs); ax.set_ylabel('LTIFR per million person-hours'); ax.legend()
    ax.set_title('Injury rates fell, but one contract worker died at Pithampur')
    save(fig, 'fig4_safety.png')

    # 5. Waste by route
    ws = X['waste']; ws = ws[ws.fy == CY].groupby('route').tonnes.sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    rec = ['Recycled', 'Reused', 'Other recovery operations']
    ax.barh(ws.index, ws.values, color=[G if k in rec else RUST for k in ws.index])
    for i, v in enumerate(ws.values):
        ax.text(v + 300, i, f'{v:,.0f} t', va='center', fontsize=10)
    ax.set_xlim(0, ws.max() * 1.2); ax.set_xlabel('Tonnes, ' + CY)
    ax.set_title(f'{m["wsd"][CY]["recovery_rate"]}% of waste recovered (green), mostly steel and aluminium scrap')
    save(fig, 'fig5_waste.png')

    # 6. Water by site
    wt = X['water']; wt = wt[wt.fy == CY]
    sites = X['sites'].set_index('site_id')
    wd = wt[wt.flow == 'withdrawal'].groupby('site_id').kl.sum(); ds = wt[wt.flow == 'discharge'].groupby('site_id').kl.sum().reindex(wd.index).fillna(0)
    cons = (wd - ds).sort_values(); names = [sites.at[s, 'town'] + (' (water stress)' if sites.at[s, 'water_stressed'] == 'Yes' else '') for s in cons.index]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(names, cons.values / 1000, color=[RUST if 'stress' in n else BLUE for n in names])
    for i, v in enumerate(cons.values):
        ax.text(v / 1000 + 2, i, f'{v:,.0f} kL', va='center', fontsize=10)
    ax.set_xlim(0, cons.max() / 1000 * 1.25); ax.set_xlabel('Water consumption, thousand kL, ' + CY)
    ax.set_title('Water consumption by site')
    save(fig, 'fig6_water.png')
    return paths


if __name__ == '__main__':
    for p in make_all():
        print(p)
