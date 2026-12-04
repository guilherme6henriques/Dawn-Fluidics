"""Add flow and pressure data to app/catalog.json.

Inputs (in data/):
  swagelok_specs.txt  pn;cv;pressure_rating_bar;orifice_mm;cracking_psig;err
                      read from the Specifications table of each product page
                      (CV Maximum / Flow Coefficient, Room Temperature Pressure
                      Rating or Maximum Inlet Pressure, Orifice, Cracking Pressure).
  FILTER_WATER below  water flow in US gal/min at 10, 50 and 100 psi drop,
                      Swagelok catalogue MS-01-92 (Filters - FW, F and TF series),
                      "Flow Data at 70 F (20 C)". Product pages carry no Cv for filters.

Per part this writes into x:
  cv     flow coefficient (valves, check valves, regulators)
  prat   room-temperature pressure rating, bar
  orif   orifice, mm
  fa,fb  filter resistance for water: dp[psi] = fa*Q + fb*Q^2, Q in US gal/min
         (laminar term scales with viscosity, quadratic term with density)
Run from the repository root:  python3 tools/add_flow_data.py
"""
import json, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'app', 'catalog.json')
SPECS = os.path.join(ROOT, 'data', 'swagelok_specs.txt')

STRAIN = (40, 140, 230, 440)
# (series, body size in 1/16 in) -> {pore: (gpm@10, gpm@50, gpm@100)}
FILTER_WATER = {
    ('FW', 4): {0.5: (0.01, 0.04, 0.12), 2: (1.7, 5.5, 8.3), 7: (1.7, 5.5, 8.3), 15: (1.7, 5.5, 8.3)},
    ('F', 2): {0.5: (0.01, 0.04, 0.12), 2: (0.08, 0.24, 0.40), 7: (0.10, 0.30, 0.48), 15: (0.12, 0.36, 0.58), 60: (0.15, 0.50, 0.70), 90: (0.20, 0.50, 0.60)},
    ('F', 4): {0.5: (0.04, 0.17, 0.29), 2: (0.24, 0.86, 1.3), 7: (0.40, 1.3, 2.0), 15: (0.50, 1.3, 2.1), 60: (0.90, 3.3, 4.6), 90: (1.2, 4.2, 6.1), 'S': (1.7, 5.6, 7.8)},
    ('F', 6): {0.5: (0.09, 0.40, 0.76), 2: (0.26, 1.1, 1.6), 7: (0.64, 2.2, 3.5), 15: (0.84, 2.6, 4.1), 60: (2.0, 6.7, 10), 90: (2.3, 7.6, 11), 'S': (4.8, 15, 19)},
    ('TF', 2): {0.5: (0.04, 0.17, 0.29), 2: (0.08, 0.24, 0.40), 7: (0.10, 0.30, 0.48), 15: (0.12, 0.36, 0.58), 60: (0.15, 0.50, 0.70), 90: (0.20, 0.50, 0.60), 'S': (0.20, 0.50, 0.60)},
    ('TF', 4): {0.5: (0.04, 0.17, 0.29), 2: (0.24, 0.86, 1.3), 7: (0.40, 1.3, 2.0), 15: (0.50, 1.3, 2.1), 60: (0.80, 2.7, 3.9), 90: (1.1, 3.4, 4.9), 'S': (1.2, 4.2, 5.6)},
    ('TF', 6): {0.5: (0.09, 0.40, 0.76), 2: (0.26, 1.1, 1.6), 7: (0.64, 2.2, 3.5), 15: (0.84, 2.6, 4.1), 60: (1.5, 4.8, 6.7), 90: (1.7, 5.5, 7.6), 'S': (2.4, 7.2, 10)},
}
FILTER_WATER[('F', 8)] = FILTER_WATER[('F', 6)]
FILTER_WATER[('TF', 8)] = FILTER_WATER[('TF', 6)]


def body(pn):
    """series and body size of a filter part number"""
    m = re.match(r'SS-(\d+)(FWS|FW|TF|F)', pn)
    if not m:
        return None
    n, s = int(m.group(1)), m.group(2)
    s = 'FW' if s.startswith('FW') else s
    if '-MM' in pn:  # metric ends: map the tube size to the body size
        n = 2 if n <= 3 else 4 if n <= 6 else 6 if n <= 10 else 8
    if s == 'FW':
        n = 4
    return s, n


def fit(rows):
    """least-squares dp = a Q + b Q^2 through the three catalogue points, a,b >= 0"""
    pts = [(q, dp) for q, dp in zip(rows, (10, 50, 100))]
    s11 = sum(q * q for q, _ in pts); s12 = sum(q ** 3 for q, _ in pts); s22 = sum(q ** 4 for q, _ in pts)
    t1 = sum(q * d for q, d in pts); t2 = sum(q * q * d for q, d in pts)
    det = s11 * s22 - s12 * s12
    a = (t1 * s22 - t2 * s12) / det; b = (s11 * t2 - s12 * t1) / det
    if a < 0:
        a, b = 0, t2 / s22
    if b < 0:
        a, b = t1 / s11, 0
    return round(a, 4), round(b, 4)


def num(s):
    try:
        return float(s)
    except ValueError:
        return None


# Gaskets for male ISO parallel (RS) ends: Swagelok product pages, Swagelok Nederland web prices, 4 Dec 2026
GASKETS = [
    ('SS-2-RS-2V', '1/8', 'V', 9.41), ('SS-4-RS-2V', '1/4', 'V', 13.32), ('SS-6-RS-2V', '3/8', 'V', 14.04), ('SS-8-RS-2V', '1/2', 'V', 15.92),
    ('SS-2-RS-2B', '1/8', 'B', 21.80), ('SS-4-RS-2B', '1/4', 'B', 13.04), ('SS-6-RS-2B', '3/8', 'B', 22.62), ('SS-8-RS-2B', '1/2', 'B', 14.35),
    ('304L-2-RSNB-2', '1/8', 'M', 12.32), ('304L-4-RSNB-2', '1/4', 'M', 14.19),
]
RING = {'V': 'fluorocarbon FKM inner ring', 'B': 'Buna inner ring', 'M': 'all-metal, 304L'}


def main():
    cat = json.load(open(CAT))
    cat['parts'] = [p for p in cat['parts'] if p['k'] != 'gasket']
    for pn, sz, ring, pr in GASKETS:
        cat['parts'].append({'p': pn, 'k': 'gasket', 'g': 'Gaskets', 'e': [], 'pr': pr,
                             't': 'Gasket for %s male ISO parallel (RS) thread, %s' % (sz, RING[ring]), 'x': {'size': sz, 'ring': ring}})
    specs = {}
    for ln in open(SPECS):
        f = ln.rstrip('\n').split(';')
        if len(f) >= 5:
            specs[f[0]] = dict(cv=num(f[1]), prat=num(f[2]), orif=num(f[3]))
    # fill check valves whose page could not be read (cracking 1/3 psig, KZ variants) from the same body
    base = lambda pn: re.sub(r'-(KZ|EP|SC11|BU|TR)', '', re.sub(r'-[\d/]+(-SC11)?$', '', pn))
    by_base = {}
    for pn, s in specs.items():
        if s['cv']:
            by_base.setdefault(base(pn), s)
    nf = 0
    for p in cat['parts']:
        x = p.get('x') or {}
        s = specs.get(p['p'])
        if p['k'] in ('check', 'ball', 'reg', 'relief'):
            if (not s or not s['cv']) and p['k'] == 'check':
                s2 = by_base.get(base(p['p']))
                if s2:
                    s = dict(s or {}, cv=s2['cv'], prat=(s or {}).get('prat') or s2['prat'], est=1)
            if s:
                for k in ('cv', 'prat', 'orif'):
                    if s.get(k):
                        x[k] = s[k]
                if s.get('est'):
                    x['cvFrom'] = 'same body'
        if p['k'] == 'filter':
            b = body(p['p']); pore = x.get('micron')
            tab = FILTER_WATER.get(b) if b else None
            if tab:
                rows = tab.get('S') if pore in STRAIN else tab.get(pore)
                if rows:
                    x['fa'], x['fb'] = fit(rows); nf += 1
        if p['k'] == 'hose':
            m = re.match(r'SS-(\d+)?(FL|FM|BHT|MBHT)?(\d+)?', p['p'])
            n = re.search(r'(\d+)(?:TA|SL|PM|BHT|MBHT)', p['p'])
            sz = int(re.search(r'SS-(?:F[LM])?(\d+)', p['p']).group(1))
            x['bore'] = round(sz / 16 * 25.4 * 0.75, 2)  # mm, estimate: 75 % of nominal size
            x['rough'] = 2.5 if re.search(r'-F[LM]', p['p']) else 1.0
        if x:
            p['x'] = x
    cat['meta']['flow'] = 'Cv, pressure ratings: Swagelok product pages; filters: MS-01-92 water flow data'
    json.dump(cat, open(CAT, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('filters with flow data', nf, 'of', sum(p['k'] == 'filter' for p in cat['parts']))
    for k in ('check', 'ball', 'reg'):
        L = [p for p in cat['parts'] if p['k'] == k]
        print(k, sum(1 for p in L if (p.get('x') or {}).get('cv')), 'of', len(L), 'with Cv')


if __name__ == '__main__':
    main()
