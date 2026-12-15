"""Build the fictional activity dataset for Trivenika Auto Components Ltd.

Trivenika is a FICTIONAL listed Indian auto components maker. Every number in
data/ is made up here, with a fixed random seed, so the dataset is the same on
every run. Nothing comes from a real company.

Run:  python gen_data.py      (writes the CSV files in data/)
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
os.makedirs(D, exist_ok=True)
rng = np.random.default_rng(2026)
FYS = ['FY2023-24', 'FY2024-25', 'FY2025-26']
FY_START = {'FY2023-24': '2023-04-01', 'FY2024-25': '2024-04-01', 'FY2025-26': '2025-04-01'}
FY_END = {'FY2023-24': '2024-03-31', 'FY2024-25': '2025-03-31', 'FY2025-26': '2026-03-31'}


def save(df, name):
    df.to_csv(os.path.join(D, name), index=False)
    print(f'{name:32s} {len(df):>6,} rows')


# ------------------------------------------------------------------ sites
sites = pd.DataFrame([
    # site_id, name, town, district, state, type, location class (RBI population groups), activity
    ['CHK', 'Chakan plant', 'Chakan', 'Pune', 'Maharashtra', 'Plant', 'Semi-urban', 'Hot forging, machining, R&D centre'],
    ['PTH', 'Pithampur plant', 'Pithampur', 'Dhar', 'Madhya Pradesh', 'Plant', 'Urban', 'Hot forging, heat treatment'],
    ['HSR', 'Hosur plant', 'Hosur', 'Krishnagiri', 'Tamil Nadu', 'Plant', 'Urban', 'Machining, transmission assemblies'],
    ['SND', 'Sanand plant', 'Sanand', 'Ahmedabad', 'Gujarat', 'Plant', 'Semi-urban', 'Aluminium high-pressure die casting'],
    ['MNS', 'Manesar plant', 'Manesar', 'Gurugram', 'Haryana', 'Plant', 'Semi-urban', 'Machining, steering and axle assemblies'],
    ['PNQ', 'Corporate office', 'Pune', 'Pune', 'Maharashtra', 'Office', 'Metropolitan', 'Corporate office'],
], columns=['site_id', 'site_name', 'town', 'district', 'state', 'site_type', 'location_class', 'activity'])
sites['water_stressed'] = sites.site_id.isin(['SND', 'MNS']).map({True: 'Yes', False: 'No'})
save(sites, 'sites.csv')

# ------------------------------------------------------------------ production (t of finished components dispatched)
prod = {
    'FY2024-25': {'CHK': 48500, 'PTH': 37800, 'HSR': 20100, 'SND': 7200, 'MNS': 17400},
    'FY2025-26': {'CHK': 52000, 'PTH': 41000, 'HSR': 21000, 'SND': 9500, 'MNS': 18500},
}
save(pd.DataFrame([(fy, s, v) for fy, d in prod.items() for s, v in d.items()],
                  columns=['fy', 'site_id', 'output_t']), 'production.csv')

# ------------------------------------------------------------------ energy activity data (as billed or metered)
# electricity in MWh; natural gas in MMBTU (GCV, as Indian gas bills state it); diesel and furnace oil in kL; LPG in t
energy_rows = []
E = {
    'FY2024-25': {
        'CHK': dict(grid=38900, solar=3300, ppa=4000, ng=356000, diesel=135, lpg=0, fo=0),
        'PTH': dict(grid=31200, solar=0, ppa=0, ng=268000, diesel=455, lpg=0, fo=620),
        'HSR': dict(grid=11900, solar=2050, ppa=6000, ng=21500, diesel=96, lpg=128, fo=0),
        'SND': dict(grid=12100, solar=1250, ppa=0, ng=158000, diesel=64, lpg=0, fo=0),
        'MNS': dict(grid=10700, solar=1350, ppa=0, ng=14200, diesel=196, lpg=151, fo=0),
        'PNQ': dict(grid=640, solar=0, ppa=0, ng=0, diesel=4, lpg=0, fo=0),
    },
    'FY2025-26': {
        'CHK': dict(grid=34000, solar=3400, ppa=9000, ng=371000, diesel=120, lpg=0, fo=0),
        'PTH': dict(grid=30500, solar=1150, ppa=0, ng=318000, diesel=410, lpg=0, fo=180),
        'HSR': dict(grid=11200, solar=2100, ppa=6500, ng=22800, diesel=90, lpg=140, fo=0),
        'SND': dict(grid=13800, solar=1800, ppa=0, ng=193000, diesel=60, lpg=0, fo=0),
        'MNS': dict(grid=9600, solar=1400, ppa=0, ng=15100, diesel=180, lpg=160, fo=0),
        'PNQ': dict(grid=650, solar=0, ppa=0, ng=0, diesel=3, lpg=0, fo=0),
    },
}
META = {
    'grid': ('Grid electricity', 'MWh', 'Electricity', 'Non-renewable'),
    'solar': ('Rooftop solar (captive)', 'MWh', 'Electricity', 'Renewable'),
    'ppa': ('Green energy open access (wind and solar)', 'MWh', 'Electricity', 'Renewable'),
    'ng': ('Natural gas (piped)', 'MMBTU (GCV)', 'Fuel', 'Non-renewable'),
    'diesel': ('High-speed diesel (DG sets, forklifts)', 'kL', 'Fuel', 'Non-renewable'),
    'lpg': ('LPG (washing and drying ovens)', 't', 'Fuel', 'Non-renewable'),
    'fo': ('Furnace oil', 'kL', 'Fuel', 'Non-renewable'),
}
for fy, d in E.items():
    for s, vals in d.items():
        for k, q in vals.items():
            if q:
                name, unit, kind, ren = META[k]
                energy_rows.append([fy, s, k, name, kind, ren, q, unit])
save(pd.DataFrame(energy_rows, columns=['fy', 'site_id', 'source_code', 'source', 'kind', 'renewable', 'quantity', 'unit']),
     'energy_activity.csv')

# ------------------------------------------------------------------ refrigerant top-ups (kg) from maintenance logs
ref = []
for fy, scale in [('FY2024-25', 1.0), ('FY2025-26', 0.9)]:
    for s, r410, r134 in [('CHK', 62, 18), ('PTH', 48, 10), ('HSR', 35, 22), ('SND', 41, 8), ('MNS', 30, 12), ('PNQ', 9, 0)]:
        ref.append([fy, s, 'R-410A', round(r410 * scale, 1)])
        if r134:
            ref.append([fy, s, 'HFC-134a', round(r134 * scale, 1)])
save(pd.DataFrame(ref, columns=['fy', 'site_id', 'gas', 'topup_kg']), 'refrigerants.csv')

# ------------------------------------------------------------------ water (kL), from meter readings
W = []
water = {
    'FY2024-25': {
        'CHK': dict(third=172000, rain=7500, ground=0, dis_third_t=61000, dis_sewer=0),
        'PTH': dict(third=58000, rain=0, ground=99000, dis_third_t=0, dis_sewer=0),
        'HSR': dict(third=21000, rain=2800, ground=50500, dis_third_t=0, dis_sewer=0),
        'SND': dict(third=52000, rain=0, ground=0, dis_third_t=0, dis_sewer=0),
        'MNS': dict(third=54500, rain=0, ground=9200, dis_third_t=21800, dis_sewer=0),
        'PNQ': dict(third=4100, rain=0, ground=0, dis_third_t=0, dis_sewer=3300),
    },
    'FY2025-26': {
        'CHK': dict(third=166500, rain=9200, ground=0, dis_third_t=57400, dis_sewer=0),
        'PTH': dict(third=60200, rain=0, ground=94100, dis_third_t=0, dis_sewer=0),
        'HSR': dict(third=22400, rain=3600, ground=47700, dis_third_t=0, dis_sewer=0),
        'SND': dict(third=60900, rain=0, ground=0, dis_third_t=0, dis_sewer=0),
        'MNS': dict(third=51800, rain=0, ground=7900, dis_third_t=19900, dis_sewer=0),
        'PNQ': dict(third=4200, rain=0, ground=0, dis_third_t=0, dis_sewer=3400),
    },
}
for fy, d in water.items():
    for s, v in d.items():
        W += [[fy, s, 'withdrawal', 'Third-party water', v['third'], ''],
              [fy, s, 'withdrawal', 'Groundwater', v['ground'], ''],
              [fy, s, 'withdrawal', 'Surface water', 0, ''],
              [fy, s, 'withdrawal', 'Seawater / desalinated water', 0, ''],
              [fy, s, 'withdrawal', 'Others (harvested rainwater)', v['rain'], ''],
              [fy, s, 'discharge', 'Sent to third-parties', v['dis_third_t'], 'Secondary treatment (own ETP and STP), then common effluent treatment plant' if v['dis_third_t'] else ''],
              [fy, s, 'discharge', 'Sent to third-parties (untreated)', v['dis_sewer'], 'No treatment (domestic sewage to municipal sewer)' if v['dis_sewer'] else '']]
save(pd.DataFrame(W, columns=['fy', 'site_id', 'flow', 'source_or_destination', 'kl', 'treatment']), 'water.csv')

# ------------------------------------------------------------------ waste streams (t), from waste registers and Form 4 returns
# (stream, BRSR category letter, route)
streams = [
    ('Plastic packaging (stretch film, liners, crates)', 'A', 'Recycled'),
    ('E-waste (IT and electronic controls)', 'B', 'Recycled'),
    ('Bio-medical waste (occupational health centres)', 'C', 'Incineration'),
    ('Construction and demolition waste', 'D', 'Reused'),
    ('Used lead-acid and lithium batteries', 'E', 'Recycled'),
    ('Used and waste oil', 'G', 'Recycled'),
    ('Spent cutting emulsion and coolant', 'G', 'Other recovery operations'),
    ('ETP sludge', 'G', 'Landfilling'),
    ('Paint and phosphate sludge', 'G', 'Other recovery operations'),
    ('Aluminium dross', 'G', 'Recycled'),
    ('Oil-soaked cotton waste and filters', 'G', 'Incineration'),
    ('Steel turnings, flash and end bits', 'H', 'Recycled'),
    ('Forging mill scale', 'H', 'Recycled'),
    ('Aluminium runners and scrap', 'H', 'Reused'),
    ('Wooden pallets and cartons', 'H', 'Recycled'),
    ('Canteen food waste', 'H', 'Other recovery operations'),
    ('Shot-blast dust and refractory', 'H', 'Landfilling'),
]
base = {  # FY2025-26 tonnes by site for each stream, same order as streams
    'CHK': [62, 3.1, 0.9, 140, 6.2, 48, 210, 95, 38, 0, 6.5, 8900, 2650, 0, 260, 118, 420],
    'PTH': [41, 1.4, 0.6, 0, 4.8, 39, 96, 70, 0, 0, 5.1, 6800, 2290, 0, 180, 84, 610],
    'HSR': [55, 2.2, 0.5, 60, 3.1, 31, 188, 41, 52, 0, 4.4, 3050, 0, 0, 230, 66, 0],
    'SND': [24, 0.8, 0.3, 0, 2.2, 12, 34, 22, 0, 610, 1.9, 0, 0, 1380, 90, 35, 140],
    'MNS': [47, 1.6, 0.4, 35, 2.6, 26, 152, 33, 41, 0, 3.6, 2580, 0, 0, 205, 58, 0],
    'PNQ': [1.2, 1.9, 0, 0, 0.4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 6.5, 0],
}
WS = []
for fy, f in [('FY2024-25', None), ('FY2025-26', 1.0)]:
    for s, vals in base.items():
        for (name, cat, route), v in zip(streams, vals):
            if fy == 'FY2024-25':
                v = v * (0.93 if cat == 'H' else 1.04)  # more scrap with higher output in FY2025-26
            v = round(v, 1)
            if v:
                WS.append([fy, s, name, cat, route, v])
save(pd.DataFrame(WS, columns=['fy', 'site_id', 'stream', 'brsr_category', 'route', 'tonnes']), 'waste_streams.csv')

# ------------------------------------------------------------------ stack monitoring (quarterly lab reports)
AIR = []
stacks = {
    'CHK': [('Forging furnace stack 1', 'NG'), ('Forging furnace stack 2', 'NG'), ('Heat treatment stack', 'NG'), ('DG set stack', 'Diesel')],
    'PTH': [('Forging furnace stack', 'NG'), ('Heat treatment stack (furnace oil)', 'FO'), ('DG set stack', 'Diesel')],
    'HSR': [('Washing oven stack', 'LPG'), ('DG set stack', 'Diesel')],
    'SND': [('Melting furnace stack', 'NG'), ('Holding furnace stack', 'NG')],
    'MNS': [('Washing oven stack', 'LPG'), ('DG set stack', 'Diesel')],
}
conc = {'NG': (110, 8, 28), 'FO': (310, 540, 95), 'Diesel': (420, 45, 60), 'LPG': (80, 5, 18)}  # NOx, SOx, PM mg/Nm3
flow = {'NG': 14000, 'FO': 9000, 'Diesel': 6500, 'LPG': 4500}
hours = {'NG': 7200, 'FO': 7000, 'Diesel': 650, 'LPG': 6400}
for fy in ['FY2024-25', 'FY2025-26']:
    for s, lst in stacks.items():
        for name, fuel in lst:
            h = hours[fuel] * (0.29 if (fuel == 'FO' and fy == 'FY2025-26') else 1)
            for q in range(1, 5):
                for p, c in zip(['NOx', 'SOx', 'PM'], conc[fuel]):
                    AIR.append([fy, s, name, fuel, f'Q{q}', p, round(c * rng.uniform(0.85, 1.15), 1),
                                round(flow[fuel] * rng.uniform(0.92, 1.08)), round(h / 4)])
save(pd.DataFrame(AIR, columns=['fy', 'site_id', 'stack', 'fuel', 'quarter', 'pollutant', 'conc_mg_nm3', 'flow_nm3_h', 'hours']),
     'stack_monitoring.csv')

# ------------------------------------------------------------------ workforce: simulate joiners and leavers, FY2023-24 to FY2025-26
CATS = {  # category: (label, year-end targets F/M for FY24, FY25, FY26, annual leaving rate M, F)
    'PE': ('Permanent employee', [(1355, 205), (1406, 214), (1454, 236)], (0.118, 0.152)),
    'OE': ('Other than permanent employee', [(102, 18), (110, 20), (118, 24)], (0.30, 0.33)),
    'PW': ('Permanent worker', [(2130, 150), (2150, 170), (2173, 192)], (0.046, 0.071)),
    'OW': ('Other than permanent worker', [(3140, 360), (3310, 390), (3492, 428)], (0.36, 0.39)),
}
SITE_SHARE = {
    'PE': {'CHK': .30, 'PTH': .17, 'HSR': .15, 'SND': .08, 'MNS': .14, 'PNQ': .16},
    'OE': {'CHK': .35, 'PTH': .15, 'HSR': .15, 'SND': .10, 'MNS': .10, 'PNQ': .15},
    'PW': {'CHK': .33, 'PTH': .27, 'HSR': .17, 'SND': .08, 'MNS': .15, 'PNQ': 0},
    'OW': {'CHK': .30, 'PTH': .26, 'HSR': .17, 'SND': .11, 'MNS': .16, 'PNQ': 0},
}
people = []
pid = 0


def rand_date(fy):
    s = pd.Timestamp(FY_START[fy]); e = pd.Timestamp(FY_END[fy])
    return s + pd.Timedelta(days=int(rng.integers(0, (e - s).days + 1)))


def new_person(cat, g, join):
    global pid
    pid += 1
    sh = SITE_SHARE[cat]
    site = rng.choice(list(sh.keys()), p=np.array(list(sh.values())) / sum(sh.values()))
    da = rng.random() < {'PE': .007, 'OE': .0, 'PW': .005, 'OW': .002}[cat]
    return dict(person_id=f'T{pid:05d}', category=cat, gender=g, site_id=site, differently_abled='Yes' if da else 'No',
                join_date=join, exit_date=pd.NaT)


for cat, (label, targets, (lm, lf)) in CATS.items():
    for g, idx, rate in [('Male', 0, lm), ('Female', 1, lf)]:
        start = round(targets[0][idx] / 1.03)
        pool = [new_person(cat, g, pd.Timestamp('2023-03-31') - pd.Timedelta(days=int(rng.integers(30, 9000)))) for _ in range(start)]
        for y, fy in enumerate(FYS):
            active = [p for p in pool if pd.isna(p['exit_date'])]
            n_exit = int(round(len(active) * rate * rng.uniform(0.92, 1.08)))
            for p in rng.choice(active, size=n_exit, replace=False):
                p['exit_date'] = rand_date(fy)
            remaining = len(active) - n_exit
            n_hire = targets[y][idx] - remaining
            for _ in range(max(n_hire, 0)):
                p = new_person(cat, g, rand_date(fy))
                # a few joiners also leave in the same year
                if rng.random() < rate / 4:
                    p['exit_date'] = p['join_date'] + pd.Timedelta(days=int(rng.integers(20, 200)))
                    if p['exit_date'] > pd.Timestamp(FY_END[fy]):
                        p['exit_date'] = pd.NaT
                pool.append(p)
            # top up for same-year leavers among new hires so the year-end target holds
            act_end = sum(1 for p in pool if p['join_date'] <= pd.Timestamp(FY_END[fy]) and (pd.isna(p['exit_date']) or p['exit_date'] > pd.Timestamp(FY_END[fy])))
            for _ in range(targets[y][idx] - act_end):
                pool.append(new_person(cat, g, rand_date(fy)))
        people += pool

roster = pd.DataFrame(people)
roster['category_label'] = roster.category.map({k: v[0] for k, v in CATS.items()})
roster['group'] = roster.category.map({'PE': 'Employee', 'OE': 'Employee', 'PW': 'Worker', 'OW': 'Worker'})
roster['permanence'] = roster.category.map({'PE': 'Permanent', 'OE': 'Other than permanent', 'PW': 'Permanent', 'OW': 'Other than permanent'})
roster['is_kmp'] = 'No'
# key managerial personnel: four permanent employees at the corporate office
kmp_idx = roster[(roster.category == 'PE') & (roster.site_id == 'PNQ') & roster.exit_date.isna() &
                 (roster.join_date < pd.Timestamp('2020-01-01'))].index
kmp_m = [i for i in kmp_idx if roster.at[i, 'gender'] == 'Male'][:3]
kmp_f = [i for i in kmp_idx if roster.at[i, 'gender'] == 'Female'][:1]
roster.loc[kmp_m + kmp_f, 'is_kmp'] = 'Yes'
roster['join_date'] = pd.to_datetime(roster.join_date).dt.date
roster['exit_date'] = pd.to_datetime(roster.exit_date).dt.date
roster = roster[['person_id', 'category', 'category_label', 'group', 'permanence', 'gender', 'differently_abled', 'site_id',
                 'is_kmp', 'join_date', 'exit_date']]
save(roster, 'workforce_roster.csv')

# ------------------------------------------------------------------ person-year records for people on the rolls on 31 March
STATE_MIN = {'Maharashtra': 14600, 'Madhya Pradesh': 12900, 'Tamil Nadu': 13700, 'Gujarat': 13100, 'Haryana': 11900}  # monthly, skilled
site_state = dict(zip(sites.site_id, sites.state))
PY = []
for fy in ['FY2024-25', 'FY2025-26']:
    end = pd.Timestamp(FY_END[fy]); start = pd.Timestamp(FY_START[fy])
    jd = pd.to_datetime(roster.join_date); ed = pd.to_datetime(roster.exit_date)
    on = roster[(jd <= end) & (ed.isna() | (ed > end))]
    infl = 1.0 if fy == 'FY2025-26' else 0.94
    for _, r in on.iterrows():
        c, g = r.category, r.gender
        st = site_state[r.site_id] if r.site_id != 'PNQ' else 'Maharashtra'
        mw = STATE_MIN[st] * (1.0 if fy == 'FY2025-26' else 0.95)
        if r.is_kmp == 'Yes':
            wage = {'Male': 21500000, 'Female': 5200000}[g] * rng.uniform(0.6, 1.5)
        elif c == 'PE':
            wage = rng.lognormal(np.log(1020000 if g == 'Male' else 930000), 0.55)
        elif c == 'OE':
            wage = rng.lognormal(np.log(430000), 0.3)
        elif c == 'PW':
            wage = rng.lognormal(np.log(468000 if g == 'Male' else 441000), 0.18)
        else:
            wage = mw * 12 * (1.0 if rng.random() < 0.41 else rng.uniform(1.04, 1.45))
        wage = round(wage * infl, -2)
        minimum = round(mw * 12, -2)
        if c in ('PE', 'OE', 'PW'):
            wage = max(wage, round(minimum * 1.12, -2))
        equal_min = 'Yes' if (c == 'OW' and abs(wage - minimum) < 1) else 'No'
        if c == 'OW' and equal_min == 'No' and wage < minimum:
            wage = minimum; equal_min = 'Yes'
        tenure_days = (end - pd.Timestamp(r.join_date)).days
        p = lambda x: 'Yes' if rng.random() < x else 'No'
        perm = c in ('PE', 'PW')
        took_leave = 'No'; returned = ''; retained = ''
        if c in ('PE', 'PW'):
            if g == 'Female' and rng.random() < 0.045:
                took_leave = 'Yes'; returned = p(0.92)
            elif g == 'Male' and rng.random() < 0.03:
                took_leave = 'Yes'; returned = p(0.99)
            if took_leave == 'Yes' and returned == 'Yes':
                retained = p(0.88 if g == 'Female' else 0.94)
        PY.append(dict(
            fy=fy, person_id=r.person_id, category=c, gender=g, site_id=r.site_id, is_kmp=r.is_kmp,
            annual_gross_wage_inr=wage, state_min_wage_annual_inr=minimum, paid_equal_to_min_wage=equal_min,
            health_insurance=p({'PE': 1, 'OE': 1, 'PW': 1, 'OW': .64}[c]),
            accident_insurance=p({'PE': 1, 'OE': 1, 'PW': 1, 'OW': 1}[c]),
            maternity_benefit=('Yes' if g == 'Female' else 'N.A.'),
            paternity_benefit=('Yes' if (g == 'Male' and c in ('PE', 'PW')) else ('No' if g == 'Male' else 'N.A.')),
            day_care_access=('Yes' if r.site_id != 'PNQ' or c == 'PE' else 'No'),
            pf_covered='Yes',
            gratuity_covered='Yes' if perm or (c == 'OE' and tenure_days > 365 * 5) else 'No',
            esi_covered='Yes' if wage / 12 <= 21000 else 'No',
            union_member=('Yes' if c == 'PW' and rng.random() < 0.84 else 'No'),
            skill_training=p({'PE': .78 if fy == 'FY2025-26' else .71, 'OE': .55, 'PW': .86 if fy == 'FY2025-26' else .80, 'OW': .62}[c]),
            hs_training=p({'PE': .92, 'OE': .95, 'PW': 1, 'OW': 1}[c]),
            career_review=p({'PE': .97 if tenure_days > 180 else 0, 'OE': .40, 'PW': .91 if fy == 'FY2025-26' else .64, 'OW': 0}[c]),
            human_rights_training=p({'PE': .88 if fy == 'FY2025-26' else .63, 'OE': .74, 'PW': .81 if fy == 'FY2025-26' else .52, 'OW': .69 if fy == 'FY2025-26' else .41}[c]),
            took_parental_leave=took_leave, returned_after_leave=returned, retained_12m_after_return=retained,
        ))
py = pd.DataFrame(PY)
save(py, 'workforce_person_year.csv')

# ------------------------------------------------------------------ board and KMP remuneration (FY2025-26, Rs)
board = pd.DataFrame([
    ['D01', 'Chairperson, non-executive non-independent', 'Male', 'No', 7800000],
    ['D02', 'Managing Director', 'Male', 'Yes', 0],          # paid as KMP; see roster
    ['D03', 'Whole-time Director (Operations)', 'Male', 'Yes', 0],
    ['D04', 'Independent Director', 'Female', 'No', 3600000],
    ['D05', 'Independent Director', 'Male', 'No', 3400000],
    ['D06', 'Independent Director', 'Female', 'No', 3500000],
    ['D07', 'Independent Director', 'Male', 'No', 3300000],
    ['D08', 'Independent Director', 'Male', 'No', 3200000],
    ['D09', 'Non-executive non-independent Director', 'Male', 'No', 2100000],
], columns=['director_id', 'role', 'gender', 'executive', 'sitting_fees_and_commission_inr'])
kmp_people = roster[roster.is_kmp == 'Yes'].person_id.tolist()
kmp_pay = py[(py.fy == 'FY2025-26') & (py.is_kmp == 'Yes')].set_index('person_id').annual_gross_wage_inr
male_kmp = [p for p in kmp_people if roster.set_index('person_id').at[p, 'gender'] == 'Male']
board.loc[board.director_id == 'D02', 'sitting_fees_and_commission_inr'] = kmp_pay[male_kmp[0]]
board.loc[board.director_id == 'D03', 'sitting_fees_and_commission_inr'] = kmp_pay[male_kmp[1]]
board['kmp_person_id'] = ''
board.loc[board.director_id == 'D02', 'kmp_person_id'] = male_kmp[0]
board.loc[board.director_id == 'D03', 'kmp_person_id'] = male_kmp[1]
board = board.rename(columns={'sitting_fees_and_commission_inr': 'remuneration_inr'})
save(board, 'board.csv')
kmp_roles = pd.DataFrame({'person_id': male_kmp[:3] + kmp_people[-1:] if len(kmp_people) == 4 else kmp_people,
                          'role': ['Managing Director', 'Whole-time Director (Operations)', 'Chief Financial Officer', 'Company Secretary']})
save(kmp_roles, 'kmp.csv')

# ------------------------------------------------------------------ hours worked (time-office systems and contractor muster rolls)
HRS = []
for fy in ['FY2024-25', 'FY2025-26']:
    end = pd.Timestamp(FY_END[fy]); start = pd.Timestamp(FY_START[fy])
    jd = pd.to_datetime(roster.join_date); ed = pd.to_datetime(roster.exit_date)
    for grp, cats, h in [('Employees', ['PE', 'OE'], 2304), ('Workers', ['PW', 'OW'], 2496)]:
        for s in sites.site_id:
            sub = roster[(roster.site_id == s) & roster.category.isin(cats)]
            jd_s = pd.to_datetime(sub.join_date); ed_s = pd.to_datetime(sub.exit_date)
            days = ((ed_s.fillna(end).clip(upper=end) - jd_s.clip(lower=start)).dt.days + 1).clip(lower=0)
            fte = days.sum() / 365
            if fte:
                HRS.append([fy, s, grp, round(fte * h * rng.uniform(0.98, 1.03))])
save(pd.DataFrame(HRS, columns=['fy', 'site_id', 'group', 'person_hours']), 'hours_worked.csv')

# ------------------------------------------------------------------ safety incident register
inc = [
    # fy, site, group, permanence, type, lost days
    ('FY2024-25', 'PTH', 'Workers', 'Other than permanent', 'Lost time injury', 42),
    ('FY2024-25', 'PTH', 'Workers', 'Permanent', 'Lost time injury', 18),
    ('FY2024-25', 'CHK', 'Workers', 'Other than permanent', 'Lost time injury', 26),
    ('FY2024-25', 'CHK', 'Workers', 'Permanent', 'Lost time injury', 9),
    ('FY2024-25', 'CHK', 'Workers', 'Other than permanent', 'High-consequence injury', 120),
    ('FY2024-25', 'HSR', 'Workers', 'Other than permanent', 'Lost time injury', 11),
    ('FY2024-25', 'MNS', 'Workers', 'Other than permanent', 'Lost time injury', 7),
    ('FY2024-25', 'MNS', 'Workers', 'Permanent', 'Lost time injury', 5),
    ('FY2024-25', 'SND', 'Workers', 'Other than permanent', 'High-consequence injury', 190),
    ('FY2024-25', 'SND', 'Workers', 'Other than permanent', 'Lost time injury', 14),
    ('FY2024-25', 'PTH', 'Workers', 'Other than permanent', 'Lost time injury', 6),
    ('FY2024-25', 'HSR', 'Workers', 'Permanent', 'Lost time injury', 4),
    ('FY2024-25', 'CHK', 'Employees', 'Permanent', 'Lost time injury', 3),
    ('FY2024-25', 'HSR', 'Employees', 'Permanent', 'Lost time injury', 5),
    ('FY2025-26', 'PTH', 'Workers', 'Other than permanent', 'Fatality', 0),
    ('FY2025-26', 'PTH', 'Workers', 'Other than permanent', 'Lost time injury', 21),
    ('FY2025-26', 'CHK', 'Workers', 'Other than permanent', 'Lost time injury', 15),
    ('FY2025-26', 'CHK', 'Workers', 'Permanent', 'High-consequence injury', 140),
    ('FY2025-26', 'CHK', 'Workers', 'Other than permanent', 'Lost time injury', 8),
    ('FY2025-26', 'HSR', 'Workers', 'Other than permanent', 'Lost time injury', 6),
    ('FY2025-26', 'SND', 'Workers', 'Other than permanent', 'Lost time injury', 12),
    ('FY2025-26', 'MNS', 'Workers', 'Permanent', 'Lost time injury', 4),
    ('FY2025-26', 'MNS', 'Workers', 'Other than permanent', 'Lost time injury', 9),
    ('FY2025-26', 'SND', 'Employees', 'Permanent', 'Lost time injury', 6),
]
rows = []
for i, (fy, s, grp, perm, typ, ld) in enumerate(inc, 1):
    rows.append([f'INC{i:03d}', fy, s, grp, perm, typ, ld])
# medical treatment and restricted work cases (recordable, no lost day beyond the shift)
for fy, n_emp, n_wkr in [('FY2024-25', 3, 19), ('FY2025-26', 2, 15)]:
    for grp, n in [('Employees', n_emp), ('Workers', n_wkr)]:
        for _ in range(n):
            i += 1
            s = rng.choice(['CHK', 'PTH', 'HSR', 'SND', 'MNS'])
            rows.append([f'INC{i:03d}', fy, s, grp, 'Permanent' if rng.random() < 0.4 else 'Other than permanent',
                         'Medical treatment case' if rng.random() < 0.7 else 'Restricted work case', 0])
save(pd.DataFrame(rows, columns=['incident_id', 'fy', 'site_id', 'group', 'permanence', 'incident_type', 'lost_days']),
     'safety_incidents.csv')

# ------------------------------------------------------------------ complaints and grievance register (all stakeholder groups)
G = []
gid = 0


def add(fy, group, topic, n, pending, upheld=0):
    global gid
    for k in range(n):
        gid += 1
        G.append([f'GRV{gid:04d}', fy, group, topic, 'Pending' if k < pending else 'Closed',
                  'Yes' if k < upheld else ('No' if topic == 'Sexual harassment' else '')])


for fy, f in [('FY2024-25', 0), ('FY2025-26', 1)]:
    add(fy, 'Communities', 'Dust and noise from plant', 3 + f, 0 + f)
    add(fy, 'Investors (other than shareholders)', 'Investor query', 0, 0)
    add(fy, 'Shareholders', 'Non-receipt of dividend or annual report', 14 - 3 * f, 0)
    add(fy, 'Employees and workers', 'Working conditions', 9 - 2 * f, 1)
    add(fy, 'Employees and workers', 'Health and safety', 6 + f, 0 + f)
    add(fy, 'Employees and workers', 'Sexual harassment', 2 + f, 0, 1 + f)
    add(fy, 'Employees and workers', 'Discrimination at workplace', 1, 0)
    add(fy, 'Employees and workers', 'Wages', 4 - f, 0)
    add(fy, 'Employees and workers', 'Child labour', 0, 0)
    add(fy, 'Employees and workers', 'Forced labour / involuntary labour', 0, 0)
    add(fy, 'Employees and workers', 'Other human rights-related issues', 0, 0)
    add(fy, 'Customers', 'Product quality (others)', 61 - 8 * f, 3 + f)
    add(fy, 'Customers', 'Delivery of essential services', 0, 0)
    add(fy, 'Customers', 'Data privacy', 0, 0)
    add(fy, 'Customers', 'Cyber-security', 0, 0)
    add(fy, 'Customers', 'Advertising', 0, 0)
    add(fy, 'Customers', 'Restrictive trade practices', 0, 0)
    add(fy, 'Customers', 'Unfair trade practices', 0, 0)
    add(fy, 'Value chain partners', 'Delayed payment', 7 - 2 * f, 0 + f)
save(pd.DataFrame(G, columns=['complaint_id', 'fy', 'stakeholder_group', 'topic', 'status_at_year_end', 'upheld']),
     'complaints_register.csv')

# ------------------------------------------------------------------ supplier master with spend (Rs, purchase ledger)
N = 960
sup = pd.DataFrame({'supplier_id': [f'S{i:04d}' for i in range(1, N + 1)]})
kinds = rng.choice(['Steel bars and billets', 'Aluminium alloy ingots', 'Bought-out parts', 'Tooling and dies', 'Consumables',
                    'Packaging', 'Logistics services', 'Maintenance services'], size=N,
                   p=[.07, .03, .40, .10, .15, .07, .08, .10])
sup['spend_category'] = kinds
sup['input_material'] = np.where(np.isin(kinds, ['Logistics services', 'Maintenance services']), 'No', 'Yes')
w = rng.pareto(1.25, N) + 0.05
w = np.where(np.isin(kinds, ['Steel bars and billets']), w * 9, w)
w = np.where(np.isin(kinds, ['Aluminium alloy ingots']), w * 6, w)
sup['weight'] = w
sup['msme'] = np.where(rng.random(N) < np.where(kinds == 'Steel bars and billets', .10, np.where(kinds == 'Aluminium alloy ingots', .2, .55)), 'Yes', 'No')
sup['in_india'] = np.where(rng.random(N) < np.where(kinds == 'Aluminium alloy ingots', .7, .95), 'Yes', 'No')
sup['trading_house'] = np.where((kinds == 'Steel bars and billets') & (rng.random(N) < .35), 'Yes',
                                np.where((kinds == 'Consumables') & (rng.random(N) < .25), 'Yes', 'No'))
sup['related_party'] = 'No'
sup.loc[sup[kinds == 'Tooling and dies'].weight.nlargest(3).index[-1], 'related_party'] = 'Yes'   # associate die shop (third-largest tooling supplier)
sup['recycled_content_pct'] = np.select([kinds == 'Steel bars and billets', kinds == 'Aluminium alloy ingots', kinds == 'Packaging'],
                                        [np.where(rng.random(N) < .45, 72, 18), np.where(rng.random(N) < .8, 95, 0), 35], 0)
sup = sup.sort_values('weight', ascending=False).reset_index(drop=True)
# assessments by value (company supplier audit programme): the biggest suppliers first
rank = np.arange(N)
sup['assessed_hs_wc'] = np.where(rank < 120, 'Yes', np.where(rng.random(N) < .05, 'Yes', 'No'))
sup['assessed_human_rights'] = np.where(rank < 95, 'Yes', 'No')
sup['assessed_environment'] = np.where(rank < 110, 'Yes', 'No')
sup['trained_on_principles'] = np.where(rank < 180, 'Yes', 'No')
target = {'FY2024-25': 1_712_40_00_000, 'FY2025-26': 1_904_60_00_000}  # Rs, cost of purchases from suppliers (goods and services)
for fy, t in target.items():
    noise = rng.uniform(0.85, 1.15, N) if fy == 'FY2024-25' else 1
    s = sup.weight * noise
    sup[f'spend_{fy}'] = (s / s.sum() * t).round(-3)
sup = sup.drop(columns='weight')
save(sup, 'suppliers.csv')

# ------------------------------------------------------------------ customers (sales ledger, Rs)
cust = []
oems = [f'Domestic OEM {c}' for c in 'ABCDEFGHIJKL']
oem_w = [22, 16, 12, 9, 7, 5, 4, 3, 2.5, 2, 1.5, 1]
for n, wgt in zip(oems, oem_w):
    cust.append([n, 'Domestic OEM', 'No', wgt])
for n, wgt in zip([f'Export OEM {c}' for c in 'ABCDEFGH'], [5.5, 3.2, 2.1, 1.6, 1.2, 0.9, 0.7, 0.5]):
    cust.append([n, 'Export OEM', 'No', wgt])
cust.append(['Trivenika Auto Components GmbH (subsidiary)', 'Related party (export)', 'Yes', 8.6])
dist_w = rng.pareto(1.6, 214) + 0.1
dist_w = dist_w / dist_w.sum() * 4.1
for i, wgt in enumerate(dist_w, 1):
    cust.append([f'Aftermarket distributor {i:03d}', 'Dealer / distributor', 'No', wgt])
cust = pd.DataFrame(cust, columns=['customer', 'customer_type', 'related_party', 'w'])
for fy, total, wshift in [('FY2024-25', 2_797_40_00_000, 1.0), ('FY2025-26', 3_108_60_00_000, 1.0)]:
    ww = cust.w * (rng.uniform(0.9, 1.1, len(cust)) if fy == 'FY2024-25' else 1)
    cust[f'sales_{fy}'] = (ww / ww.sum() * total).round(-3)
cust = cust.drop(columns='w')
save(cust, 'customers.csv')

# ------------------------------------------------------------------ financial statement extracts (standalone, Rs crore)
fin = pd.DataFrame([
    ['Revenue from operations', 2705.04, 2918.42, 3246.81],
    ['Other income', 27.16, 31.52, 38.24],
    ['Sale of products (sales ledger, excludes scrap sales and export incentives)', 2588.10, 2797.40, 3108.60],
    ['Cost of materials consumed', 1501.20, 1608.33, 1782.65],
    ['Purchase of stock-in-trade', 12.40, 14.18, 15.92],
    ['Other expenses (procured goods and services)', 410.20, 448.76, 493.11],
    ['Employee benefit expense', 312.80, 341.27, 377.64],
    ['Trade payables (closing)', 401.12, 431.74, 463.20],
    ['Net profit as per section 198, Companies Act 2013', 238.10, 262.45, 291.30],
    ['Net worth (closing)', 1842.60, 2061.90, 2318.70],
    ['Total R&D expenditure', 33.80, 37.15, 41.22],
    ['R&D on technologies that improve environmental and social impacts', 9.10, 12.06, 15.43],
    ['Total capital expenditure', 141.50, 162.40, 186.05],
    ['Capex on technologies that improve environmental and social impacts', 14.20, 21.75, 31.62],
    ['Loans and advances given (total)', 58.40, 61.30, 72.80],
    ['Loans and advances given to related parties', 18.00, 18.00, 24.00],
    ['Investments made (total, non-current and current)', 312.60, 355.10, 402.75],
    ['Investments in related parties', 46.20, 46.20, 46.20],
    ['CSR amount spent in the year', 4.48, 4.86, 5.41],
    ['Paid-up equity share capital', 62.40, 62.40, 62.40],
], columns=['line_item', 'FY2023-24', 'FY2024-25', 'FY2025-26'])
save(fin, 'financials.csv')

# ------------------------------------------------------------------ wellbeing cost ledger (Rs crore)
wb = pd.DataFrame([
    ['Group health insurance premiums (employees, workers, dependants)', 9.42, 10.36],
    ['Group personal accident and term life premiums', 2.18, 2.37],
    ['Maternity and paternity benefits paid', 1.06, 1.24],
    ['Creche operations and day care tie-ups', 0.88, 0.97],
    ['Occupational health centres and annual health checks', 1.71, 1.92],
    ['Employee assistance programme and wellness activities', 0.42, 0.55],
], columns=['item', 'FY2024-25', 'FY2025-26'])
save(wb, 'wellbeing_costs.csv')

# ------------------------------------------------------------------ revenue by product line (FY2025-26, Rs crore) for NIC split and product information
prodl = pd.DataFrame([
    ['Forged and machined powertrain parts (crankshafts, gears, shafts)', '25910', 'Forging, pressing, stamping and roll-forming of metal', 1168.85, 'Yes', 'Yes', 'Yes'],
    ['Transmission and axle assemblies', '29301', 'Manufacture of parts and accessories for motor vehicles', 1048.72, 'No', 'Yes', 'Yes'],
    ['Steering and suspension components', '29301', 'Manufacture of parts and accessories for motor vehicles', 652.61, 'No', 'Yes', 'Yes'],
    ['Aluminium die-cast EV motor and battery housings', '24320', 'Casting of non-ferrous metals', 376.63, 'Yes', 'Yes', 'Yes'],
], columns=['product_line', 'nic_code', 'nic_description', 'revenue_cr_FY2025-26', 'pcf_or_epd_available', 'recycling_disposal_info', 'safe_usage_info'])
save(prodl, 'product_lines.csv')

# ------------------------------------------------------------------ CSR projects (FY2025-26)
csr = pd.DataFrame([
    ['Education', 'Science labs and remedial classes in government schools near plants', 'Pune; Dhar', 'No', 1.42, 6800, 0.78],
    ['Empowerment', 'ITI-linked skilling for youth in manufacturing trades', 'Nuh (Haryana)', 'Yes', 1.15, 920, 0.86],
    ['Health', 'Mobile health vans and anaemia screening', 'Barwani (Madhya Pradesh)', 'Yes', 0.94, 14200, 0.91],
    ['Conservation', 'Lake rejuvenation and check dams', 'Pune; Krishnagiri', 'No', 0.88, 5100, 0.42],
    ['Infrastructure', 'Toilets and drinking water in village schools', 'Ahmedabad (Sanand)', 'No', 0.61, 3300, 0.65],
    ['Relief', 'Flood relief kits', 'Krishnagiri', 'No', 0.18, 1900, 0.95],
    ['Administrative overheads', 'Programme management and impact assessment', '-', 'No', 0.23, 0, 0],
], columns=['theme', 'project', 'districts', 'aspirational_district', 'spend_cr', 'beneficiaries', 'share_vulnerable'])
save(csr, 'csr_projects.csv')

# ------------------------------------------------------------------ training on the nine principles (P1)
tp = pd.DataFrame([
    ['Board of Directors', 4, 'Climate risk and BRSR Core (P6); human rights due diligence (P5); anti-bribery and conflict of interest (P1); responsible advocacy (P7)', 9, 9],
    ['Key Managerial Personnel', 5, 'All nine NGRBC principles; ethics and insider trading (P1); data privacy (P9)', 4, 4],
    ['Employees other than BoD and KMP', 186, 'Code of conduct (P1); safety (P3); POSH and human rights (P5); energy and waste (P6); customer quality (P9)', 1828, 1592],
    ['Workers', 412, 'Safety and machine guarding (P3); human rights and grievance channels (P5); waste segregation (P6)', 6115, 5684],
], columns=['segment', 'programmes', 'topics', 'headcount_31_mar_2026', 'persons_covered'])
save(tp, 'principle_training.csv')

# ------------------------------------------------------------------ physical inputs for Scope 3 screening (FY2025-26)
s3 = pd.DataFrame([
    ['1 Purchased goods', 'Steel bars and billets', 'Activity', 118400, 't'],
    ['1 Purchased goods', 'Aluminium alloy ingots (mostly secondary)', 'Activity', 10900, 't'],
    ['1 Purchased goods', 'Bought-out parts, consumables, packaging', 'Spend', 1124.6, 'Rs crore'],
    ['2 Capital goods', 'Plant, machinery and buildings', 'Spend', 186.05, 'Rs crore'],
    ['3 Fuel- and energy-related', 'Upstream fuel and grid losses', 'Activity', None, 'derived'],
    ['4 Upstream transport', 'Inbound steel and parts by road', 'Activity', 41_800_000, 't-km'],
    ['5 Waste', 'Waste sent to landfill and incineration', 'Activity', None, 'derived'],
    ['6 Business travel', 'Air and rail travel', 'Spend', 6.8, 'Rs crore'],
    ['7 Employee commuting', 'Company buses and own vehicles', 'Activity', 36_500_000, 'passenger-km'],
    ['9 Downstream transport', 'Outbound finished parts by road (paid by customers)', 'Activity', 23_600_000, 't-km'],
], columns=['category', 'item', 'method', 'quantity', 'unit'])
save(s3, 'scope3_activity.csv')
print('done')
