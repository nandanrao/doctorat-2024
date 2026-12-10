"""M00 scale slide, FEED EXPERIMENT side. Options A (dot map), B (cluster vs individual pictogram),
C (one dot = 1,542 people), C' (plain big numbers), D (dose per person).

Run:  /home/nandan/Documents/vlab-research/vlab/adopt/.venv/bin/python -I gen/m00feed.py
Needs: pandas, numpy, ogr2ogr (GDAL) on PATH. Writes gen/preview/m00feed-*.html and m00feed-cards.html.

Projection (shared idea with the campaign-evaluation map): plate carree with x scaled by cos(24 deg),
window lng 76.8..88.4, lat 17.6..30.7 (bbox of UP + Jharkhand + Chhattisgarh), k px per degree of latitude.

Data used, aggregates only (no IDs leave this script):
 - circles: vlab-research/campaigns/output/cities.csv (399 circles, 80 districts via disthash).
 - district assignment and a per-district weight: individual-for-balance.csv = the Jul-Sep 2020 baseline
   (1,966 rows, one treatment value per cluster, 40 treated / 40 control). It is NOT the feed sample.
 - feed sample marginals from thesis table bednets_careseeking_individual_extra.tex: 1,542 total,
   804 in campaign-treated districts, 738 in control districts.
 Dots per district = 804 (or 738) split proportional to that district's baseline respondent count: a PROXY.
 Individual treated/control split inside each district: random ~50/50 (schematic; real split not available).
"""
import os, json, math, subprocess
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, 'preview')
INDEX = os.path.join(HERE, '..', 'index.html')
CAMP = '/home/nandan/Documents/vlab-research/campaigns'
SHP = CAMP + '/India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp'
GJ = '/tmp/m00feed_states.geojson'
head = open(INDEX, encoding='utf-8').read().split('<body>')[0] + '<body>'
rng = np.random.default_rng(7)

GREEN = 'light-dark(#1f8a4c,#4cc27e)'
RED = 'light-dark(#c8322b,#f0675f)'
NAVY = 'light-dark(#1f3d7a,#5b7fc4)'   # legacy thesis "campaign" blue, only used in B's left panel

def t(x, y, s, cls='', size=16, extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" style="font-size:{size}px" {extra}>{s}</text>'
def svg(w, h, body, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">' + ''.join(body) + '</svg>'
def tag(x, y, s, anchor='start'):
    w = 6.2 * len(s) + 12
    x0 = x if anchor == 'start' else x - w
    return (f'<rect x="{x0:.1f}" y="{y-13:.1f}" width="{w:.1f}" height="18" rx="3" class="fc sm w1"/>'
            + t(x0 + 6, y, s, 'tm', 12))
def person(x, y, treated, r=1.7):
    if treated:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{GREEN}"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r-0.45:.2f}" style="fill:var(--card);stroke:{RED};stroke-width:1.1"/>'

# ---------------------------------------------------------------- geography
if not os.path.exists(GJ):
    subprocess.run(['ogr2ogr', '-f', 'GeoJSON', GJ, SHP, '-dialect', 'sqlite', '-sql',
                    'select statename, ST_SimplifyPreserveTopology(ST_Union(ST_Buffer(geometry,0.0)),0.01) '
                    'as geometry from Demographics_of_India group by statename',
                    '-lco', 'COORDINATE_PRECISION=3'], check=True)
STATES = json.load(open(GJ))['features']
STUDY = {'Uttar Pradesh': 'Uttar Pradesh', 'Jharkhand': 'Jharkhand', 'Chhatisgarh': 'Chhattisgarh'}
LON0, LON1, LAT0, LAT1 = 76.8, 88.4, 17.6, 30.7
CX = math.cos(math.radians(24))

def proj(k, ox, oy):
    return lambda lng, lat: (ox + (lng - LON0) * CX * k, oy + (LAT1 - lat) * k)

def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    return [r for p in geom['coordinates'] for r in p]

def state_paths(P, study_only_stroke=True):
    out = []
    for f in STATES:
        n = f['properties']['statename']
        d = ''.join('M' + 'L'.join(f'{P(*c)[0]:.1f},{P(*c)[1]:.1f}' for c in r) + 'Z' for r in rings(f['geometry']))
        if n in STUDY:
            out.append(f'<path d="{d}" class="fgs sm w1" style="stroke-width:1.2"/>')
        else:
            out.append(f'<path d="{d}" class="fn sg w1" style="stroke-opacity:.55"/>')
    return out

# ---------------------------------------------------------------- data (aggregates only)
cities = pd.read_csv(CAMP + '/output/cities.csv')
bal = pd.read_csv(CAMP + '/individual-for-balance.csv', usecols=['clusterid', 'treatment'])
per = bal.groupby('clusterid').agg(n=('treatment', 'size'), T=('treatment', 'first'))
del bal
assert per['T'].value_counts().to_dict() == {1: 40, 0: 40}

def lr_alloc(total, w):
    w = np.asarray(w, float); q = total * w / w.sum(); base = np.floor(q).astype(int)
    rem = total - base.sum(); base[np.argsort(-(q - base))[:rem]] += 1
    return base

per['feed'] = 0
for T, tot in ((1, 804), (0, 738)):
    m = per['T'] == T
    per.loc[m, 'feed'] = lr_alloc(tot, per.loc[m, 'n'])
assert per['feed'].sum() == 1542

def layout_people(P, kpx):
    """Return arrays x, y, treated for 1,542 dots placed in/around their district's circles."""
    X, Y, TR, AX, AY, AR = [], [], [], [], [], []
    for h, row in per.iterrows():
        cs = cities[cities.disthash == h]
        nper = lr_alloc(int(row.feed), cs.rad.values ** 2)
        treat = rng.permutation(np.arange(int(row.feed)) < round(row.feed / 2 + rng.uniform(-.5, .5)))
        i = 0
        for (_, c), n in zip(cs.iterrows(), nper):
            cx, cy = P(c.lng, c.lat); r = c.rad * kpx
            for _ in range(n):
                a = rng.uniform(0, 2 * np.pi); rr = r * np.sqrt(rng.uniform())
                X.append(cx + rr * np.cos(a)); Y.append(cy + rr * np.sin(a)); TR.append(bool(treat[i])); i += 1
                AX.append(cx); AY.append(cy); AR.append(r)
    X, Y, AX, AY, AR = map(np.array, (X, Y, AX, AY, AR))
    dmin = 3.5
    for _ in range(120):  # simple relaxation: push apart, pull back toward own circle
        dx = X[:, None] - X[None, :]; dy = Y[:, None] - Y[None, :]
        d = np.hypot(dx, dy) + np.eye(len(X)) * 99
        ov = np.clip(dmin - d, 0, None) / d * 0.5
        X += (dx * ov).sum(1); Y += (dy * ov).sum(1)
        ex, ey = X - AX, Y - AY; de = np.hypot(ex, ey)
        out = de > AR
        X[out] -= ex[out] * 0.06; Y[out] -= ey[out] * 0.06
    return X, Y, np.array(TR)

# ---------------------------------------------------------------- A: dot map
def opt_a():
    k = 39.0; P = proj(k, 18, 14); kpx = k / 111.0
    o = [f'<defs><clipPath id="m00f-clip"><rect x="10" y="6" width="452" height="528"/></clipPath></defs>',
         '<g clip-path="url(#m00f-clip)">'] + state_paths(P)
    for _, c in cities.iterrows():
        x, y = P(c.lng, c.lat)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(c.rad*kpx,1):.1f}" class="fn sm" style="stroke-width:.8;stroke-opacity:.8"/>')
    X, Y, TR = layout_people(P, kpx)
    o += [person(x, y, tr) for x, y, tr in zip(X, Y, TR)]
    o.append('</g>')
    for n, lng, lat in (('Uttar Pradesh', 80.9, 29.6), ('Jharkhand', 85.9, 24.9), ('Chhattisgarh', 80.45, 18.5)):
        x, y = P(lng, lat); o.append(t(x, y, n, 'tm b', 15, 'style="font-size:15px;paint-order:stroke;stroke:var(--card);stroke-width:4px"'))
    o.append(tag(462, 530, 'dot positions schematic · boundaries illustrative', 'end'))
    # right panel
    x0 = 500
    o.append(t(x0, 92, '1,542', 'b', 96, 'style="font-size:96px;font-weight:700;letter-spacing:-2px"'))
    o.append(t(x0 + 4, 128, 'people in the feed experiment', 'b', 24))
    o.append(t(x0 + 4, 156, 'Mar–Apr 2021, after the campaign ended', 'tm', 18))
    ly = 222
    o.append(person(x0 + 14, ly - 6, True, 7))
    o.append(t(x0 + 32, ly, 'treated: shown MNM ads for 2 weeks', '', 18))
    o.append(person(x0 + 14, ly + 30, False, 7.4).replace('stroke-width:1.1', 'stroke-width:2.4'))
    o.append(t(x0 + 32, ly + 36, 'control: no ads', '', 18))
    o.append(t(x0 + 4, ly + 86, 'Randomized person by person,', 'b', 19))
    o.append(t(x0 + 4, ly + 110, 'inside the same circles.', 'b', 19))
    o.append(t(x0 + 4, ly + 150, 'Same recruitment circles as the campaign', 'tm', 17))
    o.append(t(x0 + 4, ly + 172, 'evaluation. No campaign in the background:', 'tm', 17))
    o.append(t(x0 + 4, ly + 194, 'nothing else is running.', 'tm', 17))
    o.append(t(x0 + 4, 506, 'One dot = one respondent in the final sample (1,542).', 'tm', 13))
    o.append(t(x0 + 4, 524, 'Count per district approximated; see notes.', 'tm', 13))
    return svg(960, 540, o, 'Map of the three study states with 1,542 people as dots inside the recruitment circles, treated and control mixed'), (X, Y, TR)

# ---------------------------------------------------------------- B: cluster vs individual pictogram
def opt_b():
    o = []
    rows, cols, R, gap = 3, 4, 34, 98
    pat = [1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0]   # schematic alternation of district assignment
    def grid(x0, y0):
        return [(x0 + (i % cols) * gap, y0 + (i // cols) * gap) for i in range(rows * cols)]
    # left: campaign evaluation
    lx, ly = 30, 70
    o.append(t(lx, 36, 'Campaign evaluation', 'b', 24))
    o.append(t(lx, 60, 'whole circles assigned', 'tm', 18))
    o.append(f'<rect x="{lx}" y="{ly+4}" width="{cols*gap}" height="{rows*gap}" rx="6" style="fill:{NAVY};fill-opacity:.28"/>')
    for (x, y), p in zip(grid(lx + gap / 2, ly + 4 + gap / 2), pat):
        if p:
            o.append(f'<circle cx="{x}" cy="{y}" r="{R}" style="fill:{NAVY};fill-opacity:.55;stroke:{GREEN};stroke-width:4"/>')
            o.append(t(x, y + 7, 'T', 'mid b', 20, 'style="font-size:20px;fill:#fff"'))
        else:
            o.append(f'<circle cx="{x}" cy="{y}" r="{R}" style="fill:var(--card);stroke:{RED};stroke-width:4;stroke-dasharray:7 4"/>')
            o.append(t(x, y + 7, 'C', 'mid b', 20, f'style="font-size:20px;fill:{RED}"'))
    o.append(t(lx, ly + rows * gap + 36, 'campaign everywhere (blue); control circles cut out', 'tm', 15))
    # divider
    o.append(f'<line x1="480" y1="20" x2="480" y2="{ly+rows*gap+20}" class="sk w1" style="stroke-opacity:.25"/>')
    # right: feed experiment
    rx = 510
    o.append(t(rx, 36, 'Feed experiment', 'b', 24))
    o.append(t(rx, 60, 'people inside every circle assigned', 'tm', 18))
    rr = np.random.default_rng(3)
    for (x, y) in grid(rx + gap / 2, ly + 4 + gap / 2):
        o.append(f'<circle cx="{x}" cy="{y}" r="{R}" class="fgs sm" style="stroke-width:1.5"/>')
        n = 7; tr = rr.permutation([1, 1, 1, 0, 0, 0, rr.integers(2)])
        for j in range(n):
            a = 2 * np.pi * j / 6 + 0.3
            px, py = (x, y) if j == 6 else (x + 19 * np.cos(a), y + 19 * np.sin(a))
            o.append(person(px, py, tr[j], 6.5).replace('stroke-width:1.1', 'stroke-width:2.2'))
    o.append(t(rx, ly + rows * gap + 36, 'no campaign running; ', 'tm', 15))
    o.append(person(rx + 168, ly + rows * gap + 31, True, 5.5))
    o.append(t(rx + 179, ly + rows * gap + 36, 'treated', 'tm', 15))
    o.append(person(rx + 248, ly + rows * gap + 31, False, 5.8).replace('stroke-width:1.1', 'stroke-width:2'))
    o.append(t(rx + 259, ly + rows * gap + 36, 'control', 'tm', 15))
    o.append(tag(950, ly + rows * gap + 64, 'schematic', 'end'))
    return svg(960, 440, o, 'Pictogram: campaign evaluation assigns whole circles; feed experiment assigns people inside every circle')

# ---------------------------------------------------------------- C: one dot = 1,542 people
def opt_c():
    N = round(130_000_000 / 1542)   # 84,306
    cell = 1.8; cols = 290
    full = N // cols; rem = N - full * cols          # 290 full rows + a partial row
    fx, fy = 412, 8
    o = [f'<defs><pattern id="m00f-dot" width="{cell}" height="{cell}" patternUnits="userSpaceOnUse">'
         f'<circle cx="{cell/2}" cy="{cell/2}" r="0.62" class="fo"/></pattern>'
         '<clipPath id="m00f-lens"><circle cx="0" cy="0" r="74"/></clipPath></defs>']
    o.append(f'<rect x="{fx}" y="{fy}" width="{cols*cell:.1f}" height="{full*cell:.1f}" style="fill:url(#m00f-dot)"/>')
    o.append(f'<rect x="{fx}" y="{fy+full*cell:.1f}" width="{rem*cell:.1f}" height="{cell}" style="fill:url(#m00f-dot)"/>')
    # the one blue dot = last cell of the partial row
    bc, br = rem - 1, full
    dx, dy = fx + bc * cell + cell / 2, fy + br * cell + cell / 2
    o.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.1" class="fb"/>')
    o.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="6" class="fn sb w2"/>')
    # magnifier lens (x12) around the blue dot
    Lx, Ly, Z = dx - 130, dy - 150, 12
    o.append(f'<line x1="{dx-4:.1f}" y1="{dy-4:.1f}" x2="{Lx+52:.1f}" y2="{Ly+52:.1f}" class="sb w2"/>')
    g = [f'<g transform="translate({Lx:.1f},{Ly:.1f})"><circle r="74" class="fc"/><g clip-path="url(#m00f-lens)">']
    for r in range(br - 7, br + 1):
        for c in range(bc - 7, bc + 8):
            if r == br and c > bc: continue
            px, py = (c - bc) * cell * Z, (r - br) * cell * Z + 40
            cls = 'fb' if (r, c) == (br, bc) else 'fo'
            rad = 0.62 * Z * (1.15 if cls == 'fb' else 1)
            g.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad:.1f}" class="{cls}"/>')
    g.append('</g><circle r="74" class="fn sb w3"/></g>')
    o += g
    o.append(t(28, 62, '130,000,000', 'to', 50, 'style="font-size:50px;font-weight:700"'))
    o.append(t(30, 90, 'people reached by the campaign', 'b', 19))
    o.append(t(30, 114, f'each orange dot = 1,542 people ({N:,} dots)', 'tm', 15))
    o.append(t(28, 470, '1,542', 'tb', 50, 'style="font-size:50px;font-weight:700"'))
    o.append(t(30, 498, 'people in our feed experiment:', 'b', 19))
    o.append(t(30, 522, 'the one blue dot', 'b tb', 19))
    ty = 186; rows = [('5 months', '2 weeks'), ('3.6 ads per|reached user', '~90% reached,|4.9 ads each'),
                      ('the platform|chose who', 'we chose who')]
    o.append(t(30, ty, 'campaign', 'to b', 15)); o.append(t(210, ty, 'feed experiment', 'tb b', 15))
    y = ty + 30
    for a, b in rows:
        o.append(f'<line x1="30" y1="{y-21}" x2="385" y2="{y-21}" class="sk w1" style="stroke-opacity:.15"/>')
        nl = 1
        for j, s in enumerate((a, b)):
            for q, w in enumerate(s.split('|')):
                o.append(t(30 + j * 180, y + q * 20, w, '', 17)); nl = max(nl, q + 1)
        y += 20 * nl + 22
    return svg(960, 540, o, 'One dot equals 1,542 people: the campaign is 84,306 dots, the feed experiment is one')

# ---------------------------------------------------------------- C': plain big numbers
def opt_c2():
    o = []
    o.append(t(240, 70, 'Campaign evaluation', 'mid b to', 22))
    o.append(t(720, 70, 'Feed experiment', 'mid b tb', 22))
    o.append(t(240, 170, '130,000,000', 'mid to', 64, 'style="font-size:64px;font-weight:700;letter-spacing:-1px"'))
    o.append(t(720, 170, '1,542', 'mid tb', 76, 'style="font-size:76px;font-weight:700"'))
    o.append(t(240, 204, 'people reached (national)', 'mid tm', 18))
    o.append(t(720, 204, 'people in the final sample', 'mid tm', 18))
    o.append('<line x1="480" y1="40" x2="480" y2="420" class="sk w1" style="stroke-opacity:.25"/>')
    rows = [('5 months', '2 weeks'), ('3.6 ads per reached user', '~90% of treated reached, 4.9 ads each'),
            ('the platform chose who saw it', 'we chose who saw it')]
    for i, (a, b) in enumerate(rows):
        y = 280 + i * 50
        o.append(t(240, y, a, 'mid', 22)); o.append(t(720, y, b, 'mid', 22))
    o.append(t(480, 470, '≈ 84,000 to 1: five orders of magnitude', 'mid b', 20))
    return svg(960, 500, o, 'Plain big numbers: 130 million vs 1,542')

# ---------------------------------------------------------------- D: dose per person
def opt_d():
    o = []
    x0, x1 = 210, 930; days = 140; px = (x1 - x0) / days
    def strip(y, dur, n_rate, cls, label, sub, freq):
        o.append(f'<rect x="{x0}" y="{y}" width="{dur*px:.1f}" height="44" rx="4" class="{cls}s"/>')
        step = dur / n_rate; d = step / 2; i = 0
        while d < dur:
            xx = x0 + d * px
            o.append(f'<rect x="{xx-5:.1f}" y="{y+8}" width="10" height="28" rx="2" class="{cls}"/>')
            d += step; i += 1
        o.append(t(20, y + 22, label, 'b', 20)); o.append(t(20, y + 42, sub, 'tm', 15))
        o.append(t(x0 + dur * px + 12 if dur < 50 else x0, y + 70 if dur >= 50 else y + 28, freq, 'b', 17))
    o.append(t(20, 32, 'One reached person’s feed, same time scale', 'b', 22))
    strip(70, 140, 3.6, 'fo', 'Campaign', '~130M people', '3.6 ads over 20 weeks: about one every 6 weeks')
    strip(190, 14, 4.9, 'fb', 'Feed experiment', 'treated people', '4.9 ads in 2 weeks: one every 3 days')
    # week axis
    y = 290
    o.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" class="sk w1"/>')
    for w in range(0, 21, 2):
        xx = x0 + w * 7 * px
        o.append(f'<line x1="{xx:.1f}" y1="{y-4}" x2="{xx:.1f}" y2="{y+4}" class="sk w1"/>')
        o.append(t(xx, y + 22, str(w), 'mid tm', 14))
    o.append(t(x1, y + 44, 'weeks', 'end tm', 14))
    o.append(t(20, 340, 'Breadth vs depth: the campaign is huge in people and thin per person;', 'tm', 16))
    o.append(t(20, 362, 'the feed experiment is tiny in people and concentrated per person.', 'tm', 16))
    o.append(tag(930, 362, 'ad ticks evenly spaced at the average rate', 'end'))
    return svg(960, 380, o, 'Ads per reached person: campaign 3.6 over 20 weeks vs feed experiment 4.9 over 2 weeks')

# ---------------------------------------------------------------- write
SRC_MAP = ('Circles: vlab-research/campaigns/output/cities.csv (399 circles, 80 districts). States: Demographics_of_India.shp '
           '(Esri India via ArcGIS Hub; not the World Bank boundaries). Dots: 1,542 from thesis Table A (feed sample); 804/738 '
           'split by campaign-district arm from bednets_careseeking_individual_extra.tex; per-district counts allocated '
           'proportional to the Jul–Sep 2020 baseline respondents in individual-for-balance.csv (proxy, not the feed sample); '
           'individual T/C inside each district random 50/50 (schematic).')
SRC_FACTS = ('Thesis ch.2 body.tex: 130M reached and 3.6 impressions per reached user (conclusion, national); 90% reached, 4.9 ads '
             'each, N=1,542 (feed experiment section); campaign live in study states Aug 19 2020 – Jan 6 2021 (20 weeks).')
a_svg, _ = opt_a()
OPTS = [
    ('a', 'A · Dot map: 1,542 people inside the same circles', a_svg,
     'Same three-state zoom and circle outlines as the campaign-evaluation map, but no blue: the campaign is over. Each dot is one person in the final sample; filled green = treated (shown ads), hollow red = control, mixed inside every circle.',
     'Strongest single picture for (a)–(d) at once and pairs naturally with the companion map. But the per-district counts are a proxy (baseline respondents rescaled to the real 804/738 arm totals) and dots spill outside small circles at this zoom, so it must carry the "schematic" tag.',
     SRC_MAP, 'Done (script); swap in real per-district feed counts if the feed microdata are available.'),
    ('b', 'B · Cluster vs individual: who gets assigned', opt_b(),
     'Twelve abstract circles twice. Left: the campaign runs everywhere (blue) and whole circles are assigned, control circles cut out. Right: no campaign, and the people inside every circle are assigned one by one.',
     'The clearest explanation of the design difference; works as a stand-alone build step or as an inset to A. Carries no scale and no geography, so it complements rather than replaces A or C.',
     'Schematic; colours follow the thesis map (green treated, red control) with redundant marks (solid vs dashed outline, filled vs hollow).', 'Done.'),
    ('c', 'C · One dot = 1,542 people', opt_c(),
     'The campaign’s 130 million reached users drawn as 84,306 orange dots, each worth 1,542 people; the whole feed experiment is the single blue dot at the end of the last row (magnified in the lens). Facts underneath: 5 months vs 2 weeks, 3.6 vs 4.9 ads, platform vs us.',
     'Makes the five orders of magnitude felt without a log scale: the field reads as a texture and the one dot needs a callout to be found, which is exactly the point. On a projector the dots blur into a tint; that is fine, but test it. Orange/blue here follow the deck convention (platform vs we), not the legacy map blue.',
     SRC_FACTS, 'Done (pattern fill, light SVG).'),
    ('c2', 'C′ · Plain big numbers (control for C)', opt_c2(),
     'The same facts with no graphic: two big numbers and three paired rows.',
     'Faster to read and easiest to say aloud; but "130,000,000 vs 1,542" is read as two numbers, not as a ratio. C beats it if you pause on the slide; C′ wins if the slide is shown for under 15 seconds.',
     SRC_FACTS, 'Done.'),
    ('d', 'D · Breadth vs depth: one person’s feed', opt_d(),
     'On one 20-week axis, a reached person’s ads: the campaign drips 3.6 ads over 20 weeks (about one every 6 weeks); the feed experiment packs 4.9 ads into 2 weeks (one every 3 days).',
     'Shows the flip side of scale: the tiny experiment gives each person a much stronger dose, which also explains why its effect is larger (closer to treatment-on-the-treated). Caveat: 3.6 is a national average over the whole campaign, and the conclusion says six months while the study-state window is 20 weeks.',
     SRC_FACTS, 'Done; ticks are averages, not real delivery timing.'),
]
cards = []
for k, title, s, desc, why, src, eff in OPTS:
    art = (f'<article class="card wide"><div class="fig">{s}</div><h4>{title}</h4><p>{desc}</p>'
           f'<p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>')
    cards.append(art)
    open(os.path.join(PREV, f'm00feed-{k}.html'), 'w').write(head + '<main style="padding:16px">' + art + '</main></body></html>')
open(os.path.join(PREV, 'm00feed-cards.html'), 'w').write('\n'.join(cards))
print(per[['n', 'feed']].describe().loc[['min', 'max']].to_dict())
print('ok')
