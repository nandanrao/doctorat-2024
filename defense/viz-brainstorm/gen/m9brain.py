"""M9 brainstorm: stratification + price for the Ch2 malaria recruitment (echo of Ch1's priced grid).

Run:  python3 -I gen/m9brain.py      (stdlib only; ogr2ogr on PATH for the map cards)
Writes gen/preview/m9brain-cards.html (just the <article> cards), gen/preview/m9brain.html (full preview page).
Does NOT touch index.html.

Data (read-only, district aggregates only):
  ma.csv     malaria-no-more/analysis/analysis/data/raw/ma.csv  (80 districts as run; thesis analyses 79)
             kutchas = scoping share in non-solid homes; cost_per_completion = INR per completed scoping survey (Aug 2020);
             audienced = non-solid lookalike ad set added. Prices exist per district only, never per dwelling stratum.
  cities.csv vlab-research/campaigns/output/cities.csv (399 circles, joined on disthash: 80/80 match;
             include_audience agrees with ma.csv audienced for 80/80).
  outline    Esri India Demographics_of_India.shp dissolved to states (as in m00map.py); illustrative.
"""
import csv, json, math, os, statistics as st, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, 'preview')
INDEX = os.path.join(HERE, '..', 'index.html')
MA = os.path.expanduser('~/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv')
CAMP = os.path.expanduser('~/Documents/vlab-research/campaigns')
SHP = os.path.join(CAMP, 'India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp')
USD = 74.0
Q = 0.30  # non-solid quota

# ---------------------------------------------------------------- data
D = []
for r in csv.DictReader(open(MA)):
    D.append(dict(h=r['disthash'], k=float(r['kutchas']), p=float(r['puccas']), c=float(r['cost_per_completion']),
                  aud=r['audienced'] == 'True'))
N = len(D)
assert N == 80
C = [d['c'] for d in D]
LC = [math.log(c) for c in C]
corr_k = st.correlation(LC, [d['k'] for d in D]); corr_p = st.correlation(LC, [d['p'] for d in D])

def qs(xs):
    xs = sorted(xs); q1, q2, q3 = st.quantiles(xs, n=4)
    return dict(n=len(xs), min=xs[0], q1=q1, med=q2, q3=q3, max=xs[-1])

GROUPS = {
    'all': qs(C),
    'below30': qs([d['c'] for d in D if d['k'] < Q]), 'above30': qs([d['c'] for d in D if d['k'] >= Q]),
    'aud': qs([d['c'] for d in D if d['aud']]), 'noaud': qs([d['c'] for d in D if not d['aud']]),
}
NB = sum(d['k'] < Q for d in D); NA = N - NB
NAUD = sum(d['aud'] for d in D)
assert all(d['k'] < Q for d in D if d['aud'])  # every lookalike district is below quota in the scoping data
MEDC = GROUPS['all']['med']
SPREAD = max(C) / min(C)

def inr(c): return f'₹{c:.0f}'
def usd(c): return f'${c/USD:.2f}'

# ---------------------------------------------------------------- svg helpers
def T(x, y, s, cls='', size=None, extra=''):
    st_ = f' style="font-size:{size}px"' if size else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}"{st_} {extra}>{s}</text>'

HALO = 'paint-order="stroke" stroke="var(--card)" stroke-width="4" stroke-linejoin="round"'

def svg(body, h, label):
    return f'<svg viewBox="0 0 960 {h}" width="100%" role="img" aria-label="{label}">{body}</svg>'

def seq(t):
    """sequential orange for price, t in [0,1]; CSS color-mix so light/dark both work."""
    return f'color-mix(in srgb, var(--chp) {int(12 + 88 * t)}%, var(--card))'

LO, HI = math.log(13), math.log(400)
def tlog(c): return (math.log(c) - LO) / (HI - LO)
PTICKS = [20, 30, 50, 100, 200, 300]

def title(t1, t2):
    return T(24, 30, t1, 'b', 20) + T(24, 52, t2, 'tm s13')

def foot(y, extra=''):
    s = f'Data: ma.csv, {N} districts as run (thesis analyses 79); cost per completed survey in the Aug 2020 scoping run, one price per district. ₹→$ at ~74.'
    o = T(24, y, s, 'tm s12')
    if extra:
        o += T(24, y + 16, extra, 'tm s12')
    return o

# ---------------------------------------------------------------- 1. scatter family
def scatter(mode):
    H = 500 if mode != 'marg' else 540
    X0, X1, Y0, Y1 = 90, 660, 92, 420   # plot box
    if mode == 'marg':
        X0, X1, Y0, Y1 = 90, 610, 190, 450
    def sx(k): return X0 + (k - 0.10) / (0.50 - 0.10) * (X1 - X0)
    def sy(c): return Y1 - tlog(c) * (Y1 - Y0)
    o = []
    hd = {'quad': ('Who needs the extra ad set, and what does it cost there?',
                   'each dot is a district; one price per district, need = how far below the 30% non-solid quota the scoping sample fell'),
          'marg': ('Need and price, with their distributions',
                   'top: how many districts at each non-solid share · right: how many at each price'),
          'region': ('The lookalike rule lives on the left of the quota line',
                     'all 42 districts that got a non-solid lookalike ad set sat below 30% non-solid in the scoping data')}[mode]
    if mode == 'marg':
        o.append(T(24, 30, hd[0], 'b', 20) + T(24, 52, hd[1], 'tm s13'))
    else:
        o.append(title(*hd))
    # decision region shading
    if mode == 'region':
        o.append(f'<rect x="{X0}" y="{Y0}" width="{sx(Q)-X0:.1f}" height="{Y1-Y0}" class="fbs" fill-opacity=".55"/>')
        o.append(T(X0 + 8, Y0 + 18, 'below quota: lookalike eligible', 'tb b s13'))
        o.append(T(sx(Q) + 8, Y0 + 18, 'at or above quota: broad ads suffice', 'tm s13'))
    # grid + axes
    for c in PTICKS:
        y = sy(c)
        o.append(f'<line x1="{X0}" x2="{X1}" y1="{y:.1f}" y2="{y:.1f}" class="sm grid w1"/>')
        o.append(T(X0 - 8, y + 4, inr(c), 'end s12 tm'))
    for k in [0.1, 0.2, 0.3, 0.4, 0.5]:
        x = sx(k)
        o.append(T(x, Y1 + 18, f'{k*100:.0f}%', 'mid s12 tm'))
    o.append(f'<line x1="{X0}" x2="{X1}" y1="{Y1}" y2="{Y1}" class="sm w1"/>')
    o.append(T((X0 + X1) / 2, Y1 + 38, 'share of scoping respondents in non-solid (kutcha) homes', 'mid s13'))
    o.append(T(0, 0, 'cost per completed survey (log)', 'mid s13', None, f'transform="translate(30 {(Y0+Y1)/2:.0f}) rotate(-90)"'))
    # quota line
    xq = sx(Q)
    o.append(f'<line x1="{xq:.1f}" x2="{xq:.1f}" y1="{Y0-4}" y2="{Y1}" class="sk w2 dash"/>')
    if mode == 'marg':
        o.append(T(xq + 6, Y1 - 8, '30% quota', 's12 b', None, HALO))
    else:
        o.append(T(xq, Y0 - 12, '30% non-solid quota', 'mid s12 b'))
    def quads():
      o = []
      if mode == 'quad':
        ym = sy(MEDC)
        o_line.append(f'<line x1="{X0}" x2="{X1}" y1="{ym:.1f}" y2="{ym:.1f}" class="sm w1 dash"/>')
        o.append(T(X1, ym - 6, f'median {inr(MEDC)}', 'end s12 tm', None, HALO))
        cnt = lambda f: sum(1 for d in D if f(d))
        qd = [((X0 + 8, Y0 + 16), 'start', 'short of quota, expensive', cnt(lambda d: d['k'] < Q and d['c'] >= MEDC)),
              ((X1 - 8, Y0 + 16), 'end', 'on quota, expensive', cnt(lambda d: d['k'] >= Q and d['c'] >= MEDC)),
              ((X0 + 8, Y1 - 10), 'start', 'short of quota, cheap', cnt(lambda d: d['k'] < Q and d['c'] < MEDC)),
              ((X1 - 8, Y1 - 10), 'end', 'on quota, cheap', cnt(lambda d: d['k'] >= Q and d['c'] < MEDC))]
        for (x, y), anc, lab, n in qd:
            o.append(T(x, y, f'{lab} · {n}', f'b s13 {"end" if anc=="end" else ""}', None, HALO))
      return o
    o_line = []
    q_o = quads()
    o += o_line
    # dots
    for d in sorted(D, key=lambda d: d['aud']):
        x, y = sx(d['k']), sy(d['c'])
        if d['aud']:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="fb sc w1"/>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="fc sb w2"/>')
    o += q_o
    # marginals
    if mode == 'marg':
        bins = [0.10 + 0.025 * i for i in range(17)]
        def hcount(f, key, edges):
            out = []
            for a, b in zip(edges, edges[1:]):
                out.append((sum(1 for d in D if a <= key(d) < b and f(d)), sum(1 for d in D if a <= key(d) < b and not f(d))))
            return out
        hx = hcount(lambda d: d['aud'], lambda d: d['k'], bins)
        u = 5.2
        for (a, b), (na, nn) in zip(zip(bins, bins[1:]), hx):
            x = sx(a) + 1; w = sx(b) - sx(a) - 2
            o.append(f'<rect x="{x:.1f}" y="{Y0-8-na*u:.1f}" width="{w:.1f}" height="{na*u:.1f}" class="fb"/>')
            o.append(f'<rect x="{x:.1f}" y="{Y0-8-(na+nn)*u:.1f}" width="{w:.1f}" height="{nn*u:.1f}" class="fbs"/>')
        pe = [math.exp(LO + (HI - LO) * i / 14) for i in range(15)]
        hy = hcount(lambda d: d['aud'], lambda d: d['c'], pe)
        for (a, b), (na, nn) in zip(zip(pe, pe[1:]), hy):
            y = sy(b) + 1; hh = sy(a) - sy(b) - 2
            o.append(f'<rect x="{X1+8}" y="{y:.1f}" width="{na*u:.1f}" height="{hh:.1f}" class="fb"/>')
            o.append(f'<rect x="{X1+8+na*u:.1f}" y="{y:.1f}" width="{nn*u:.1f}" height="{hh:.1f}" class="fbs"/>')
        o.append(f'<line x1="{X1+8}" x2="{X1+8}" y1="{Y0}" y2="{Y1}" class="sm w1"/>')
        o.append(f'<line x1="{X0}" x2="{X1}" y1="{Y0-8}" y2="{Y0-8}" class="sm w1"/>')
    # legend / side notes
    LX = 700 if mode != 'marg' else 760
    ly = 120 if mode != 'marg' else 210
    o.append(f'<circle cx="{LX+6}" cy="{ly-5}" r="5.5" class="fb"/>' + T(LX + 18, ly, f'lookalike added ({NAUD})', 's13'))
    o.append(f'<circle cx="{LX+6}" cy="{ly+17}" r="5" class="fc sb w2"/>' + T(LX + 18, ly + 22, f'broad ads only ({N-NAUD})', 's13'))
    if mode == 'marg':
        o.append(f'<rect x="{LX}" y="{ly+34}" width="12" height="10" class="fb"/><rect x="{LX+14}" y="{ly+34}" width="12" height="10" class="fbs"/>' + T(LX + 32, ly + 44, 'same split in bars', 's12 tm'))
    ny = ly + 70
    notes = {'quad': [f'Price varies {SPREAD:.0f}× ({inr(min(C))}–{inr(max(C))}).',
                      f'Non-solid share barely tracks it', f'(corr with log price {corr_k:+.2f}).',
                      'Need and price are separate', 'axes: the optimizer has to', 'trade them off.'],
             'marg': [f'{NB} of {N} districts fell short', 'of the 30% quota.',
                      f'Price: median {inr(MEDC)} ({usd(MEDC)}),', f'IQR {inr(GROUPS["all"]["q1"])}–{inr(GROUPS["all"]["q3"])}.'],
             'region': [f'Left of the line: {NB} districts,', f'{NAUD} got the lookalike,', f'{NB-NAUD} did not.',
                        f'Right of the line: {NA} districts,', 'none got it.', '',
                        'The rule also needed the', 'district to be saturated or', 'affordable (live data).']}[mode]
    for i, s in enumerate(notes):
        o.append(T(LX, ny + i * 19, s, 's13' if i else 's13 b'))
    o.append(foot(H - 26 if mode != 'region' else H - 10, '' if mode == 'region' else 'Filled = a non-solid lookalike ad set was added (cities.csv include_audience = ma.csv audienced).'))
    lab = {'quad': 'need vs price scatter with quadrants', 'marg': 'need vs price scatter with marginal histograms',
           'region': 'need vs price scatter, decision region shaded'}[mode]
    return svg(''.join(o), H, lab)

# ---------------------------------------------------------------- 2. two stacked histograms (unit squares, one per district)
NBIN = 16
PE = [math.exp(LO + (HI - LO) * i / NBIN) for i in range(NBIN + 1)]  # log-uniform bins 15..400
def price_bins(ds):
    out = [[] for _ in range(NBIN)]
    for d in ds:
        i = min(int(tlog(d['c']) * NBIN), NBIN - 1)
        out[i].append(d)
    return out
KE = [0.10 + 0.025 * i for i in range(17)]
def share_bins(ds):
    out = [[] for _ in range(16)]
    for d in ds:
        out[min(int((d['k'] - 0.10) / 0.025), 15)].append(d)
    return [sorted(c, key=lambda d: not d['aud']) for c in out]

def squares(cols, y_base, X0, X1, u, cls):
    o = []; bw = (X1 - X0) / len(cols)
    for i, col in enumerate(cols):
        for j, d in enumerate(col):
            c = cls(d) if callable(cls) else cls
            o.append(f'<rect x="{X0+i*bw+1.5:.1f}" y="{y_base-(j+1)*u+1:.1f}" width="{bw-3:.1f}" height="{u-2:.1f}" rx="1.5" class="{c}"/>')
    o.append(f'<line x1="{X0}" x2="{X1}" y1="{y_base}" y2="{y_base}" class="sm w1"/>')
    return ''.join(o)

def med_iqr(stats, y_base, ph, X0, X1, medcls):
    def px(c): return X0 + tlog(c) * (X1 - X0)
    xm = px(stats['med'])
    return (f'<line x1="{xm:.1f}" x2="{xm:.1f}" y1="{y_base+2}" y2="{y_base-ph+4}" class="sk w2"/>'
            + T(xm + 6, y_base - ph + 14, f'median {inr(stats["med"])} ({usd(stats["med"])})', f's12 b {medcls}', None, HALO)
            + f'<line x1="{px(stats["q1"]):.1f}" x2="{px(stats["q3"]):.1f}" y1="{y_base+7}" y2="{y_base+7}" class="sk w3"/>')

def side_label(y_base, X0, label, sub, stats, cls=''):
    o = T(X0 - 14, y_base - 50, label, f'end b s13 {cls}') + T(X0 - 14, y_base - 32, sub, 'end tm s12')
    if stats:
        o += T(X0 - 14, y_base - 14, f'IQR {inr(stats["q1"])}–{inr(stats["q3"])} (bar)', 'end tm s12')
    return o

def price_axis(y, X0, X1, usd_row=True, label='cost per completed survey in the district (log scale; one square = one district)'):
    o = []
    for c in PTICKS:
        x = X0 + tlog(c) * (X1 - X0)
        o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y}" y2="{y+5}" class="sm w1"/>')
        o.append(T(x, y + 19, inr(c), 'mid s12'))
        if usd_row:
            o.append(T(x, y + 33, usd(c), 'mid s12 tm'))
    o.append(T((X0 + X1) / 2, y + (52 if usd_row else 36), label, 'mid s13'))
    return ''.join(o)

def hist2(mode):
    X0, X1, u = 230, 920, 11
    if mode == 'quota':
        hd = ('Districts short of the non-solid quota are not the expensive ones',
              'same x-axis: price per completed survey; split by whether the scoping sample reached 30% non-solid')
        top = [d for d in D if d['k'] >= Q]; bot = [d for d in D if d['k'] < Q]
        tl = (f'at/above 30% ({len(top)})', 'non-solid share ≥ quota', GROUPS['above30'])
        bl = (f'below 30% ({len(bot)})', 'short of the non-solid quota', GROUPS['below30'])
        note = (f'Medians {inr(GROUPS["above30"]["med"])} vs {inr(GROUPS["below30"]["med"])}: '
                'falling short on non-solid respondents does not go with a higher price.')
    else:
        hd = ('Where the lookalike was added, recruiting was no dearer',
              'same x-axis: price per completed survey; split by whether a non-solid lookalike ad set was added')
        top = [d for d in D if not d['aud']]; bot = [d for d in D if d['aud']]
        tl = (f'broad ads only ({len(top)})', 'no lookalike', GROUPS['noaud'])
        bl = (f'lookalike added ({len(bot)})', 'non-solid ad set on top', GROUPS['aud'])
        note = (f'Medians {inr(GROUPS["noaud"]["med"])} vs {inr(GROUPS["aud"]["med"])}; '
                f'the {sum(d["c"] > GROUPS["aud"]["max"] for d in D)} districts dearer than {inr(GROUPS["aud"]["max"])} both had broad ads only.')
    tc, tm_ = ('fg', 'tm') if mode == 'quota' else ('fo', 'to')
    ct, cb = price_bins(top), price_bins(bot)
    m = max(len(c) for c in ct + cb)
    ph = m * u + 22
    yt = 70 + ph; yb = yt + 22 + ph
    o = [title(*hd),
         squares(ct, yt, X0, X1, u, tc), med_iqr(tl[2], yt, ph, X0, X1, tm_), side_label(yt, X0, *tl, tm_),
         squares(cb, yb, X0, X1, u, 'fb'), med_iqr(bl[2], yb, ph, X0, X1, 'tb'), side_label(yb, X0, *bl, 'tb'),
         price_axis(yb + 10, X0, X1)]
    H = yb + 10 + 52 + 70
    o.append(T(24, H - 46, note, 's13'))
    o.append(foot(H - 22))
    return svg(''.join(o), H, f'two stacked price histograms by {mode}')

def hist_dual():
    """top: price histogram (orange); bottom: non-solid share histogram (blue) on its own axis, quota marked."""
    X0, X1, u = 230, 920, 10
    cp = price_bins(D); ck = share_bins(D)
    ph1 = max(map(len, cp)) * u + 22; ph2 = max(map(len, ck)) * u + 22
    y1 = 70 + ph1; y2 = y1 + 50 + 20 + ph2
    o = [title(f'Two facts about each district: its price and its dwelling mix',
               'top: what one completed survey cost · bottom: share of scoping respondents in non-solid homes, against the 30% quota')]
    o.append(squares(cp, y1, X0, X1, u, 'fo') + med_iqr(GROUPS['all'], y1, ph1, X0, X1, 'to')
             + side_label(y1, X0, f'price ({N})', f'{SPREAD:.0f}× spread', GROUPS['all'], 'to'))
    o.append(price_axis(y1 + 10, X0, X1, False, 'cost per completed survey (log)'))
    o.append(squares(ck, y2, X0, X1, u, lambda d: 'fb' if d['aud'] else 'fbs'))
    def kx(k): return X0 + (k - 0.10) / 0.40 * (X1 - X0)
    xq = kx(Q)
    o.append(f'<line x1="{xq:.1f}" x2="{xq:.1f}" y1="{y2+4}" y2="{y2-ph2+4}" class="sk w2 dash"/>')
    o.append(T(xq + 6, y2 - ph2 + 14, 'quota 30%', 's12 b'))
    o.append(T(xq - 6, y2 - ph2 + 14, f'{NB} short', 'end s12 tb b', None, HALO))
    o.append(T(xq + 6, y2 - ph2 + 30, f'{NA} reach it', 's12 tm'))
    for k in [0.1, 0.2, 0.3, 0.4, 0.5]:
        o.append(T(kx(k), y2 + 18, f'{k*100:.0f}%', 'mid s12'))
    o.append(T((X0 + X1) / 2, y2 + 36, 'share in non-solid (kutcha) homes; dark = lookalike ad set added', 'mid s13'))
    o.append(side_label(y2, X0, f'non-solid share ({N})', 'quota: 30% per district', None, 'tb'))
    H = y2 + 36 + 70
    o.append(T(24, H - 46, f'Separate axes on purpose: price and need are different facts about a district (corr of log price with non-solid share {corr_k:+.2f}).', 's13'))
    o.append(foot(H - 22))
    return svg(''.join(o), H, 'price histogram above non-solid share histogram')


# ---------------------------------------------------------------- 3. maps
COS = math.cos(math.radians(24))
class Proj:
    def __init__(self, lng0, lat0, lng1, lat1, x, y, h):
        self.lng0, self.lat1, self.x, self.y = lng0, lat1, x, y
        self.k = h / (lat1 - lat0); self.w = (lng1 - lng0) * COS * self.k; self.h = h
    def __call__(self, lng, lat): return self.x + (lng - self.lng0) * COS * self.k, self.y + (self.lat1 - lat) * self.k
    def km(self, r): return r / 111.32 * self.k

STUDY = {'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
def load_states():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'o.geojson')
        sql = ("select statename, ST_SimplifyPreserveTopology(ST_Union(ST_Buffer(geometry,0.0005)),0.02) as geometry "
               "from Demographics_of_India group by statename")
        subprocess.run(['ogr2ogr', '-f', 'GeoJSON', out, SHP, '-dialect', 'sqlite', '-sql', sql,
                        '-lco', 'COORDINATE_PRECISION=3'], check=True, capture_output=True)
        return json.load(open(out))['features']

def rings(g): return g['coordinates'] if g['type'] == 'Polygon' else [r for p in g['coordinates'] for r in p]
def path(feats, P):
    out = []
    for f in feats:
        for ring in rings(f['geometry']):
            pts = []
            for xy in ring:
                q = tuple(f'{v:.1f}' for v in P(*xy))
                if not pts or q != pts[-1]: pts.append(q)
            if len(pts) >= 4: out.append('M' + 'L'.join(f'{x} {y}' for x, y in pts) + 'Z')
    return ''.join(out)

CIRC = list(csv.DictReader(open(os.path.join(CAMP, 'output/cities.csv'))))
for c in CIRC:
    c['rad'] = float(c['rad']); c['lng'] = float(c['lng']); c['lat'] = float(c['lat'])
BYH = {d['h']: d for d in D}
assert {c['disthash'] for c in CIRC} == set(BYH)
assert all((c['include_audience'] == 'True') == BYH[c['disthash']]['aud'] for c in CIRC)
ZB = (77.0, 18.7, 88.0, 30.6)
# price classes: quintiles of district price
QC = st.quantiles(C, n=5)
def pclass(c): return sum(c >= q for q in QC)  # 0..4
KC = [0.20, 0.25, 0.30, 0.35]
def kclass(k): return sum(k >= q for q in KC)

def map_layer(P, colour, min_r=2.2, ring_aud=False, clip=''):
    o = [f'<g clip-path="url(#{clip})">'] if clip else ['<g>']
    for c in sorted(CIRC, key=lambda c: -c['rad']):
        x, y = P(c['lng'], c['lat']); r = max(P.km(c['rad']), min_r)
        d = BYH[c['disthash']]
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" style="fill:{colour(d)}" class="sk" stroke-width=".5" stroke-opacity=".5"/>')
    o.append('</g>')
    return ''.join(o)

def pcolour(d): return seq(pclass(d['c']) / 4)
def kcolour(d): return f'color-mix(in srgb, var(--tgt) {int(12 + 88 * kclass(d["k"]) / 4)}%, var(--card))'

def legend_steps(x, y, colours, labels, head, w=46):
    o = [T(x, y - 10, head, 's13 b')]
    for i, (col, lab) in enumerate(zip(colours, labels)):
        o.append(f'<rect x="{x+i*w}" y="{y}" width="{w-2}" height="14" style="fill:{col}" class="sm w1" stroke-opacity=".4"/>')
        o.append(T(x + i * w + (w - 2) / 2, y + 30, lab, 'mid s12'))
    return ''.join(o)

def map_price(states):
    H = 600
    P = Proj(*ZB, 24, 70, 470)
    study = [f for f in states if f['properties']['statename'] in STUDY]
    others = [f for f in states if f['properties']['statename'] not in STUDY]
    o = [title('Every district has its own price', 'circles = the ad-targeting circles of each district, shaded by what a completed survey cost there (quintiles)'),
         f'<clipPath id="m9bA"><rect x="{P.x}" y="{P.y}" width="{P.w:.1f}" height="{P.h}"/></clipPath>',
         f'<g clip-path="url(#m9bA)"><path d="{path(others, P)}" class="fgs sc w1"/><path d="{path(study, P)}" class="fgs sk w1" stroke-opacity=".6"/></g>',
         map_layer(P, pcolour, clip='m9bA'),
         f'<rect x="{P.x}" y="{P.y}" width="{P.w:.1f}" height="{P.h}" class="fn sm w1"/>']
    LX = P.x + P.w + 34
    labs = [f'<{QC[0]:.0f}', f'{QC[0]:.0f}–{QC[1]:.0f}', f'{QC[1]:.0f}–{QC[2]:.0f}', f'{QC[2]:.0f}–{QC[3]:.0f}', f'≥{QC[3]:.0f}']
    ncls = [sum(pclass(d['c']) == i for d in D) for i in range(5)]
    o.append(legend_steps(LX, 110, [seq(i / 4) for i in range(5)], labs, '₹ per completed survey (price quintiles)'))
    o.append(T(LX, 160, 'districts per class: ' + ' · '.join(map(str, ncls)) + ' (ties at ₹100)', 'tm s12'))
    o += [T(LX, 210, f'{SPREAD:.0f}× from cheapest to dearest', 'b', 18),
          T(LX, 236, f'{inr(min(C))} ({usd(min(C))}) to {inr(max(C))} ({usd(max(C))})', 's13'),
          T(LX, 280, 'Within each district, two strata', 'b s13'),
          f'<rect x="{LX}" y="292" width="{0.7*380:.0f}" height="22" class="fos"/><rect x="{LX+0.7*380:.0f}" y="292" width="{0.3*380:.0f}" height="22" class="fbs"/>',
          T(LX + 6, 308, 'solid / semi-solid · quota 70%', 's12'), T(LX + 0.7 * 380 + 6, 308, 'non-solid · 30%', 's12'),
          T(LX, 334, 'share the district\'s one price;', 'tm s13'),
          T(LX, 352, 'per-stratum prices were not saved.', 'tm s13'),
          T(P.x, P.y + P.h + 20, 'Uttar Pradesh (north), Jharkhand (east), Chhattisgarh (south); boundaries illustrative; circles to scale, min radius 2.2 px', 'tm s12'),
          foot(H - 22)]
    return svg(''.join(o), H, 'map of district circles shaded by price')

def map_pair(states):
    H = 520
    P1 = Proj(*ZB, 24, 76, 380); P2 = Proj(*ZB, 24 + P1.w + 40, 76, 380)
    study = [f for f in states if f['properties']['statename'] in STUDY]
    o = [title('Price map vs need map: different districts light up',
               'left: cost per completed survey (orange, quintiles) · right: non-solid share in scoping (blue); ring = lookalike added')]
    for P, col, cid, head in [(P1, pcolour, 'm9bB1', 'price'), (P2, kcolour, 'm9bB2', 'non-solid share')]:
        o += [f'<clipPath id="{cid}"><rect x="{P.x:.1f}" y="{P.y}" width="{P.w:.1f}" height="{P.h}"/></clipPath>',
              f'<g clip-path="url(#{cid})"><path d="{path(study, P)}" class="fgs sk w1" stroke-opacity=".5"/></g>',
              map_layer(P, col, 2.0, clip=cid),
              T(P.x, P.y - 8, head, 'b s13')]
        if col is kcolour:
            o.append(f'<g clip-path="url(#{cid})">')
            seen = set()
            for c in sorted(CIRC, key=lambda c: -c['rad']):
                if BYH[c['disthash']]['aud'] and c['disthash'] not in seen:
                    seen.add(c['disthash'])
                    x, y = P(c['lng'], c['lat']); r = max(P.km(c['rad']), 2.0) + 2.5
                    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" class="fn sk w1"/>')
            o.append('</g>')
    LX = P2.x + P2.w + 26
    labs = [f'<{QC[0]:.0f}', '', '', '', f'≥{QC[3]:.0f}']
    o.append(legend_steps(LX, 110, [seq(i / 4) for i in range(5)], [f'₹{QC[0]:.0f}', '', '', '', f'₹{QC[3]:.0f}+'], 'price', 30))
    o.append(legend_steps(LX, 190, [kcolour(dict(k=v)) for v in [0.15, 0.22, 0.27, 0.32, 0.4]], ['<20%', '', '', '', '35%+'], 'non-solid', 30))
    o += [f'<circle cx="{LX+8}" cy="268" r="7" class="fn sk w1"/>', T(LX + 22, 273, 'lookalike (largest', 's12'), T(LX + 22, 289, 'circle per district)', 's12'),
          T(LX, 330, f'corr(log price,', 's13'), T(LX, 348, f'non-solid) = {corr_k:+.2f}', 's13 b'),
          T(24, H - 44, 'Boundaries illustrative; circles to scale (min 2 px). Rings mark one circle per lookalike district.', 'tm s12'),
          foot(H - 22)]
    return svg(''.join(o), H, 'side by side maps of price and non-solid share')

# ---------------------------------------------------------------- 4. own ideas
def ladder():
    """80 columns sorted by price: top = one price bar per district; bottom = scoping dwelling mix with quota tick."""
    H = 470; X0 = 150; cw = 9.6
    Ds = sorted(D, key=lambda d: d['c'])
    o = [title('One price per district, two strata inside it',
               'columns = districts sorted by price · top: one price (a single bar) · bottom: scoping dwelling mix against the 70/30 quota')]
    yb = 230; hmax = 150
    for c in [20, 50, 100, 300]:
        y = yb - tlog(c) * hmax
        o.append(f'<line x1="{X0}" x2="{X0+N*cw}" y1="{y:.1f}" y2="{y:.1f}" class="sm grid w1"/>' + T(X0 - 8, y + 4, inr(c), 'end s12 tm'))
    for i, d in enumerate(Ds):
        x = X0 + i * cw; h = tlog(d['c']) * hmax
        o.append(f'<rect x="{x:.1f}" y="{yb-h:.1f}" width="{cw-1.6:.1f}" height="{h:.1f}" class="fo"/>')
        # dwelling mix 0..1 on 140px; solid/semi on top (orange-s), non-solid at bottom (blue)
        top, hh = 262, 140
        ns = d['k'] * hh
        o.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{cw-1.6:.1f}" height="{hh-ns:.1f}" class="fos"/>')
        o.append(f'<rect x="{x:.1f}" y="{top+hh-ns:.1f}" width="{cw-1.6:.1f}" height="{ns:.1f}" class="{"fb" if d["aud"] else "fbs"}"/>')
    yq = 262 + 140 * (1 - Q)
    o.append(f'<line x1="{X0-4}" x2="{X0+N*cw+4}" y1="{yq:.1f}" y2="{yq:.1f}" class="sk w2 dash"/>')
    o.append(T(X0 + N * cw + 8, yq + 4, '30%', 's12 b'))
    o += [T(X0 - 52, 140, 'price', 'end s13 b'), T(X0 - 52, 156, 'per', 'end s12 tm'), T(X0 - 52, 170, 'survey', 'end s12 tm'),
          T(X0 - 8, 300, 'solid / semi', 'end s13 b'), T(X0 - 8, 316, 'quota 70%', 'end s12 tm'),
          T(X0 - 8, 380, 'non-solid', 'end s13 b tb'), T(X0 - 8, 396, 'quota 30%', 'end s12 tm'),
          T(X0, 420, 'blue below the dashed line = the non-solid stratum came up short in scoping; dark blue = lookalike ad set added', 's12 tm'),
          foot(H - 22)]
    return svg(''.join(o), H, 'price ladder with dwelling mix per district')

def budget():
    """What ₹1,000 buys in the cheapest, middle and dearest district; split by the 70/30 quota (arithmetic, schematic split)."""
    H = 440
    Ds = sorted(D, key=lambda d: d['c'])
    picks = [('cheapest district', Ds[0]), ('middle district (rank 40 of 80)', Ds[39]), ('dearest district', Ds[-1])]
    o = [title('What ₹1,000 of ads buys depends on the district',
               'completed surveys per ₹1,000 = 1,000 ÷ the district\'s price; the 70/30 quota then says how many of each dwelling type to keep')]
    y = 110
    for lab, d in picks:
        n = 1000 / d['c']; nn = int(round(n))
        n_ns = int(round(nn * Q)); n_s = nn - n_ns
        o.append(T(24, y + 4, lab, 'b s13'))
        o.append(T(24, y + 22, f'{inr(d["c"])} per survey ({usd(d["c"])})', 's12 tm'))
        x = 250
        for j in range(nn):
            cls = 'fos so' if j < n_s else 'fb'
            col, row = j % 30, j // 30
            o.append(f'<circle cx="{x+col*16:.1f}" cy="{y+row*16:.1f}" r="6" class="{cls}" stroke-width="1"/>')
        o.append(T(x + 30 * 16 + 14, y + 5, f'≈{n:.0f}', 'b', 22))
        o.append(T(x + 30 * 16 + 14, y + 24, f'{n_s} solid/semi + {n_ns} non-solid', 's12 tm'))
        y += 16 * ((nn - 1) // 30 + 1) + 62
    o += [f'<circle cx="30" cy="{y-8}" r="6" class="fos so" stroke-width="1"/>', T(42, y - 3, 'solid / semi-solid (70%)', 's12'),
          f'<circle cx="230" cy="{y-8}" r="6" class="fb"/>', T(242, y - 3, 'non-solid (30%)', 's12'),
          T(24, y + 22, 'Schematic split: the 70/30 division is the quota applied to the count, not observed per-stratum prices.', 's12 tm'),
          foot(H - 22)]
    return svg(''.join(o), H, 'pictogram of surveys bought per 1000 rupees in three districts')

def treemap():
    """Ch1-grid echo: districts as tiles in price order, each tile split into two strata by quota (area), tile colour = district price."""
    H = 434
    Ds = sorted(D, key=lambda d: d['c'])
    o = [title(f'{N} districts × 2 strata, one price tag per district',
               'each tile is a district, coloured by its price; inside it the two strata it is stratified into, 70 / 30 by quota (schematic split)')]
    cols, tw, th, gx, gy, X0, Y0 = 16, 46, 58, 4, 4, 24, 72
    for i, d in enumerate(Ds):
        r, c = divmod(i, cols)
        x = X0 + c * (tw + gx); y = Y0 + r * (th + gy)
        t = pclass(d['c']) / 4
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="3" style="fill:{seq(t)}"/>')
        # two cells: solid/semi 70% top, non-solid 30% bottom, separated by card-coloured line
        ys = y + th * 0.7
        o.append(f'<line x1="{x}" x2="{x+tw}" y1="{ys:.1f}" y2="{ys:.1f}" class="sc w2"/>')
        o.append(f'<rect x="{x+3}" y="{ys+3:.1f}" width="{tw-6}" height="{th*0.3-6:.1f}" rx="2" class="{"fb" if d["aud"] else "fbs"}"/>')
        o.append(T(x + tw / 2, y + 26, f'₹{d["c"]:.0f}', f'mid s12 b{" tc" if t >= .75 else ""}'))
    LX = X0 + cols * (tw + gx) + 14
    labs = [f'<{QC[0]:.0f}', '', '', '', f'≥{QC[3]:.0f}']
    o.append(legend_steps(LX, 100, [seq(i / 4) for i in range(5)], [f'₹{QC[0]:.0f}', '', '', '', f'₹{QC[3]:.0f}+'], 'district price', 18))
    o += [f'<rect x="{LX}" y="160" width="16" height="12" class="fb"/>', T(LX + 22, 170, 'non-solid', 's12'), T(LX + 22, 186, 'stratum,', 's12'),
          T(LX + 22, 202, 'lookalike', 's12'),
          f'<rect x="{LX}" y="222" width="16" height="12" class="fbs sb w1"/>', T(LX + 22, 232, 'non-solid,', 's12'), T(LX + 22, 248, 'broad ads', 's12'),
          T(LX, 284, 'upper 70% of tile:', 's12 tm'), T(LX, 300, 'solid / semi stratum', 's12 tm'),
          foot(H - 22, 'Same price printed in both strata of a tile because only district prices exist.')]
    return svg(''.join(o), H, 'tile grid of districts with two strata each, coloured by price')

# ---------------------------------------------------------------- cards
SRC = ('<code>malaria-no-more/analysis/analysis/data/raw/ma.csv</code> (80 districts as run; district aggregates only)'
       '; lookalike flag = <code>cities.csv include_audience</code> (matches ma.csv for 80/80); rule from <code>vlab-research/campaigns/monitor.ipynb</code>.'
       ' Script <code>gen/m9brain.py</code>.')
SRC_MAP = SRC + ' Map: <code>vlab-research/campaigns/output/cities.csv</code> circles joined on disthash (80/80); Esri state outline, illustrative.'

def build():
    states = load_states()
    cards = [
        ('A1 · Need vs price, four quadrants', scatter('quad'),
         'Each district is a dot: x = non-solid share in the scoping sample (30% quota line), y = cost per completed survey (log). Quadrants split at the quota and the median price; filled = lookalike added.',
         'Weakness: quadrant split at the median price is arbitrary, and most dots crowd the left half, so the "on quota" quadrants are thin.', SRC),
        ('A2 · Need vs price, with marginal histograms', scatter('marg'),
         'The same scatter with stacked histograms on both margins (dark = lookalike districts), so the audience sees both distributions and the joint cloud at once.',
         'Weakness: three charts in one; too much for a 30-second slide unless the margins are built up one at a time.', SRC),
        ('A3 · Need vs price, decision region shaded', scatter('region'),
         'Shades the "below quota" side where the lookalike rule could fire; filled blue dots show where it did. Makes the targeting decision legible without per-stratum prices.',
         'Weakness: the real rule used the live non-solid share and live saturation/price, not this scoping share, so the shaded edge is approximate (it still separates all 42 perfectly).', SRC),
        ('B1 · Two price histograms: short of quota vs on quota', hist2('quota'),
         f'One square per district on a shared log price axis. Top: {NA} districts whose scoping sample reached 30% non-solid; bottom: the {NB} that fell short. Medians and IQR bars marked.',
         'Weakness: the top group is only 12 districts, so its shape is noisy; the message is a near-null ("no price gap").', SRC),
        ('B2 · Two price histograms: lookalike added vs not', hist2('aud'),
         f'Same shared axis; top = broad ads only ({N-NAUD}), bottom = lookalike added ({NAUD}). Shows the extra non-solid ad set went to districts across most of the price range (all but the two dearest).',
         'Weakness: the lookalike rule itself used price ("affordable"), so this partly shows the rule, not a finding.', SRC),
        ('B3 · Price histogram over non-solid share histogram', hist_dual(),
         'Top: the price distribution of all districts (orange). Bottom: the non-solid share distribution on its own axis with the 30% quota, so "68 short of quota" is visible.',
         'Weakness: two different x-axes stacked invite the eye to align them; needs a clear verbal "these are separate".', SRC),
        ('C1 · Price map: circles shaded by cost per completed survey', map_price(states),
         'The actual targeting circles of the 80 districts, shaded by district price in quintiles, plus a 70/30 bar that says both strata share that price.',
         'Weakness: many circles are a few pixels wide at true scale; geography is not the point of the slide, so the map may distract.', SRC_MAP),
        ('C2 · Price map vs need map, side by side', map_pair(states),
         'Two small maps of the same circles: left shaded by price, right by non-solid share, rings on lookalike districts. Different districts light up on each.',
         'Weakness: side-by-side small multiples at slide size are hard to compare circle by circle; the point (weak correlation) is easier to read off a scatter.', SRC_MAP),
        ('D1 · Price ladder with the dwelling mix under each district', ladder(),
         'Districts sorted by price, one bar each (one price per district). Beneath, each district\'s scoping dwelling mix against the 30% quota line; dark blue = lookalike added. Closest echo of Ch1\'s grid without faking per-cell prices.',
         'Weakness: 80 thin columns; the bottom strip is a wall of near-identical bars because most districts sit at 20–28% non-solid.', SRC),
        ('D2 · What ₹1,000 buys in three districts', budget(),
         f'Pictogram: ₹1,000 ÷ price = completed surveys in the cheapest, middle and dearest district; each split 70/30 by the quota. Turns the {SPREAD:.0f}× spread into counts the audience can see. <span class="pill">Schematic split</span>',
         'Weakness: the ₹1,000 budget and the 70/30 split of the dots are illustrative arithmetic, not what was spent or recruited.', SRC),
        ('D3 · Ch1-style tile grid: 80 districts × 2 strata, one price tag each', treemap(),
         'Each tile = a district coloured by its price quintile with the price printed; inside, the two strata (70 / 30 by quota) and whether the non-solid stratum had its own lookalike ad set. <span class="pill">Schematic split</span>',
         'Weakness: tiles are equal-sized and the 70/30 split is the quota, not data; dense at slide size.', SRC),
    ]
    head = open(INDEX, encoding='utf-8').read().split('<body>')[0] + '<body>'
    arts = []
    for h, s, p, w, src in cards:
        arts.append(f'<article class="card wide"><div class="fig">{s}</div><h4>{h}</h4><p>{p}</p><p class="why">{w}</p>'
                    f'<dl><dt>Source</dt><dd>{src}</dd></dl></article>')
    open(os.path.join(PREV, 'm9brain-cards.html'), 'w', encoding='utf-8').write('\n'.join(arts) + '\n')
    page = (head + '<main><section class="sec"><h2>M9 brainstorm · stratification + price</h2><div class="grid">'
            + '\n'.join(arts) + '</div></section></main></body></html>')
    open(os.path.join(PREV, 'm9brain.html'), 'w', encoding='utf-8').write(page)
    # stats
    print(f'N={N} below30={NB} above30={NA} lookalike={NAUD} spread={SPREAD:.1f}x corr_k={corr_k:+.3f} corr_p={corr_p:+.3f}')
    print('price quintile cuts', [round(q) for q in QC])
    for g, v in GROUPS.items():
        print(g, {k: (round(x) if k != 'n' else x) for k, x in v.items()})
    print('wrote', len(arts), 'cards')

if __name__ == '__main__':
    build()
