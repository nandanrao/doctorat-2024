"""M00 scale slide: whole-slide compositions (960x540) putting both Ch2 designs on one slide.

Writes gen/preview/m00slide-{a..e}.html (standalone previews), gen/preview/m00slide-cards.html (cards only).
Data (read-only):
  circles     /home/nandan/Documents/vlab-research/campaigns/output/cities.csv
  assignment  /home/nandan/Documents/vlab-research/campaigns/individual-for-balance.csv  (aggregated: clusterid -> treatment;
              treatment is constant within cluster, 40 x '1' / 40 x '0'; '1' = treated, checked against Clusters.png:
              Sonbhadra, Kheri, Sitapur = red/control = '0'; Bijnor, Jalaun = green/treated = '1')
  outlines    Demographics_of_India.shp dissolved by state with ogr2ogr (cached in /tmp/m00slide/)
Run: python3 -I gen/m00slide.py
"""
import csv, json, math, os, random, subprocess, collections

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, 'preview')
INDEX = os.path.join(HERE, '..', 'index.html')
CAMP = '/home/nandan/Documents/vlab-research/campaigns'
SHP = CAMP + '/India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp'
CACHE = '/tmp/m00slide'

# ------------------------------------------------------------------ data
def load_states():
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, 'st.geojson')
    if not os.path.exists(f):
        subprocess.run(['ogr2ogr', '-f', 'GeoJSON', f, SHP, '-dialect', 'sqlite', '-sql',
                        'select statename, ST_Union(ST_Buffer(geometry,0.001)) as geometry from Demographics_of_India group by statename',
                        '-simplify', '0.03', '-lco', 'COORDINATE_PRECISION=3'], check=True)
    return json.load(open(f))['features']

STATES = load_states()
CIRCLES = list(csv.DictReader(open(CAMP + '/output/cities.csv')))
ASSIGN = {}
for row in csv.DictReader(open(CAMP + '/individual-for-balance.csv')):  # aggregate only: cluster -> arm
    ASSIGN[row['clusterid']] = row['treatment']
del row
# 22 campaign states (thesis Fig. note), mapped to shapefile spellings
CAMP_STATES = {'Manipur', 'Assam', 'Andhra Pradesh', 'NCT of Delhi', 'Gujarat', 'Maharashtra', 'Meghalaya', 'Karnataka',
               'Nagaland', 'Orissa', 'Rajasthan', 'Tamil Nadu', 'Tripura', 'West Bengal', 'Sikkim', 'Arunachal Pradesh',
               'Mizoram', 'Bihar', 'Madhya Pradesh', 'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
STUDY = {'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}

BLUE = '#3d5fa6'   # legacy "national campaign" blue from the thesis map (faint background only)
TR = '#1b7837'     # treated: dark green outline (campaign shows through)
CO = '#d6604d'     # control: white hole, light red outline
TRD = '#1b7837'; COD = '#f4a582'  # feed dots: dark green vs light salmon (lightness differs -> CVD-safe)

# ------------------------------------------------------------------ svg helpers
def t(x, y, s, cls='', size=16, extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" style="font-size:{size}px" {extra}>{s}</text>'
def rect(x, y, w, h, style, rx=4):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" style="{style}"/>'
def ln(x0, y0, x1, y1, style):
    return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" style="{style}"/>'
def frame(body, label):
    return (f'<svg viewBox="0 0 960 540" role="img" aria-label="{label}">'
            '<rect x="0" y="0" width="960" height="540" style="fill:var(--card);stroke:var(--rule)"/>' + ''.join(body) + '</svg>')
def tag(x, y, s='schematic'):
    w = 7.2 * len(s) + 12
    return rect(x, y - 13, w, 18, 'fill:none;stroke:var(--mut);stroke-dasharray:3 2', 3) + t(x + 6, y, s, 'tm', 12)

class Proj:
    def __init__(self, lon0, lon1, lat0, lat1, x, y, w, h):
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        s = min(w / ((lon1 - lon0) * self.k), h / (lat1 - lat0))
        self.s = s
        self.cx, self.cy = x + w / 2, y + h / 2
        self.lonc, self.latc = (lon0 + lon1) / 2, (lat0 + lat1) / 2
        self.box = (x, y, w, h)
    def __call__(self, lon, lat):
        return self.cx + (lon - self.lonc) * self.k * self.s, self.cy - (lat - self.latc) * self.s
    def km(self, km):
        return km / 111.0 * self.s

def geom_path(g, P):
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    d = []
    for poly in polys:
        for ring in poly:
            pts = [P(*c) for c in ring]
            d.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
    return ''.join(d)

def study_map(P, mode, uid, ndots=1542, seed=7, dot_r=1.15):
    """mode 'camp': 22 states faint blue, treated circles green outline, control circles punched white.
       mode 'feed': no blue, grey circles, schematic person-dots (treated/control mixed)."""
    x, y, w, h = P.box
    o = [f'<clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{uid})">']
    for f in STATES:
        nm = f['properties']['statename']
        fill = f'fill:{BLUE};fill-opacity:.32' if (mode == 'camp' and nm in CAMP_STATES) else 'fill:var(--neu-s)'
        o.append(f'<path d="{geom_path(f["geometry"], P)}" style="{fill};stroke:var(--card);stroke-width:.7"/>')
    for f in STATES:
        if f['properties']['statename'] in STUDY:
            o.append(f'<path d="{geom_path(f["geometry"], P)}" style="fill:none;stroke:var(--mut);stroke-width:1.1"/>')
    cs = sorted(CIRCLES, key=lambda r: -float(r['rad']))
    if mode == 'camp':
        for r in cs:
            cx, cy = P(float(r['lng']), float(r['lat'])); rr = max(P.km(float(r['rad'])), 1.6)
            if ASSIGN.get(r['disthash']) == '0':
                o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" style="fill:var(--card);stroke:{CO};stroke-width:1.1"/>')
        for r in cs:
            cx, cy = P(float(r['lng']), float(r['lat'])); rr = max(P.km(float(r['rad'])), 1.6)
            if ASSIGN.get(r['disthash']) == '1':
                o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" style="fill:{BLUE};fill-opacity:.35;stroke:{TR};stroke-width:1.6"/>')
    else:
        for r in cs:
            cx, cy = P(float(r['lng']), float(r['lat'])); rr = max(P.km(float(r['rad'])), 1.6)
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" style="fill:var(--card);stroke:var(--mut);stroke-width:.7"/>')
        # schematic: ndots people, allocated to circles in proportion to radius, random position, random arm
        rnd = random.Random(seed)
        wts = [float(r['rad']) for r in cs]
        tot = sum(wts)
        dots = []
        for _ in range(ndots):
            r = rnd.choices(cs, weights=wts)[0]
            a = rnd.random() * 2 * math.pi; q = math.sqrt(rnd.random()) * float(r['rad'])
            lon = float(r['lng']) + q * math.cos(a) / 111.0 / P.k; lat = float(r['lat']) + q * math.sin(a) / 111.0
            px, py = P(lon, lat)
            dots.append((px, py, rnd.random() < .5))
        for px, py, tr in dots:
            o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{dot_r}" style="fill:{TRD if tr else COD}"/>')
    o.append('</g>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" style="fill:none;stroke:var(--rule)"/>')
    return o

ZOOM = (75.0, 90.0, 17.6, 30.6)   # three study states with neighbours for context

# ------------------------------------------------------------------ A: two maps side by side
def opt_a():
    o = [t(24, 40, 'Same circles, two designs', 'b ser', 28)]
    cols = [(24, 'camp', 'Campaign evaluation', 'kept the campaign vs cut out of it: we compare only inside circles',
             '≈130,000,000', 'people reached nationally · Aug 2020 – Jan 2021', 'The platform chose who saw the ads.', 'to'),
            (492, 'feed', 'Feed experiment', 'each dot a person; ads or no ads drawn person by person',
             '1,542', 'people analysed · Mar – Apr 2021, after the campaign', 'We chose who saw the ads.', 'tb')]
    for x0, mode, name, sub, big, cap, line, lc in cols:
        o.append(t(x0, 80, name, 'b', 22))
        o.append(t(x0, 100, sub, 'tm', 13.5))
        P = Proj(*ZOOM, x0, 108, 444, 288)
        o += study_map(P, mode, 'clipA' + mode)
        o.append(t(x0 + 222, 450, big, 'b mid', 48))
        o.append(t(x0 + 222, 473, cap, 'tm mid', 15))
        o.append(t(x0 + 222, 506, line, f'b mid {lc}', 21))
    # legends inside maps (bottom-left)
    lx, ly = 32, 382
    o.append(rect(lx - 4, ly - 34, 232, 46, 'fill:var(--card);fill-opacity:.9;stroke:none'))
    o.append(rect(lx, ly - 28, 14, 10, f'fill:{BLUE};fill-opacity:.32', 1) + t(lx + 20, ly - 19, 'campaign (not the study)', '', 12.5))
    o.append(f'<circle cx="{lx+7}" cy="{ly-3}" r="5.5" style="fill:{BLUE};fill-opacity:.35;stroke:{TR};stroke-width:1.6"/>')
    o.append(t(lx + 16, ly + 1, 'kept ads', '', 12.5))
    o.append(f'<circle cx="{lx+86}" cy="{ly-3}" r="5.5" style="fill:var(--card);stroke:{CO};stroke-width:1.2"/>')
    o.append(t(lx + 95, ly + 1, 'cut out (control)', '', 12.5))
    lx = 500
    o.append(rect(lx - 4, ly - 18, 200, 28, 'fill:var(--card);fill-opacity:.9;stroke:none'))
    o.append(f'<circle cx="{lx+6}" cy="{ly-4}" r="3.5" style="fill:{TRD}"/>' + t(lx + 14, ly + 1, 'ads', '', 12.5))
    o.append(f'<circle cx="{lx+52}" cy="{ly-4}" r="3.5" style="fill:{COD}"/>' + t(lx + 60, ly + 1, 'no ads', '', 12.5))
    o.append(tag(852, 128))
    o.append(t(936, 532, 'Circles and district arms: real (cities.csv). Dots: 1,542 = real count, positions and arms schematic. Boundaries illustrative.', 'tm end', 11))
    return o

# ------------------------------------------------------------------ B: nesting by place
def opt_b():
    o = [t(24, 32, 'Nested by place, not by person', 'b ser', 24)]
    o.append(tag(860, 30, 'not to scale'))
    # L1 India
    o.append(rect(20, 46, 920, 470, f'fill:{BLUE};fill-opacity:.22;stroke:{BLUE};stroke-width:1.2', 8))
    o.append(t(36, 72, 'India · 22 campaign states', 'b', 18))
    o.append(t(924, 80, '≈130M', 'b end', 34))
    o.append(t(924, 98, 'reached by the campaign', 'tm end', 13))
    # L2 study states
    o.append(rect(50, 106, 860, 400, 'fill:var(--card);fill-opacity:.55;stroke:var(--mut);stroke-width:1.2', 8))
    o.append(t(66, 130, '3 study states: Uttar Pradesh, Jharkhand, Chhattisgarh', 'b', 16))
    o.append(t(66, 148, 'campaign runs here too, outside the circles: not compared', 'tm', 13))
    # L3 circles split
    x3, y3, w3, h3 = 80, 162, 800, 334
    o.append(rect(x3, y3, w3 / 2, h3, f'fill:{BLUE};fill-opacity:.28;stroke:{TR};stroke-width:2.5', 6))
    o.append(rect(x3 + w3 / 2, y3, w3 / 2, h3, f'fill:var(--card);stroke:{CO};stroke-width:2.5;stroke-dasharray:7 4', 6))
    o.append(t(x3 + 16, y3 + 26, '39 districts&#8217; circles kept the campaign', 'b', 16))
    o.append(t(x3 + w3 - 16, y3 + 26, '40 districts&#8217; circles cut out', 'b end', 16))
    o.append(t(x3 + 16, y3 + 46, 'treated', 'tm', 13))
    o.append(t(x3 + w3 - 16, y3 + 46, 'control', 'tm end', 13))
    # L4 surveyed (straddles the split)
    x4, y4, w4, h4 = 230, 218, 500, 186
    o.append(rect(x4, y4, w4, h4, 'fill:var(--card);stroke:var(--ink);stroke-width:2', 6))
    o.append(t(x4 + 16, y4 + 44, '8,253', 'b', 38))
    o.append(t(x4 + 16, y4 + 66, 'surveyed in the circles', 'b', 15))
    o.append(t(x4 + 16, y4 + 85, 'panel 5,201 + cross-section 3,052', 'tm', 13))
    o.append(t(x4 + 16, y4 + 104, 'campaign evaluation measures these', 'tm', 13))
    # L5 feed (overlaps the surveyed box, sticks out below: new March recruits)
    x5, y5, w5, h5 = 372, 330, 236, 152
    o.append(rect(x5, y5, w5, h5, 'fill:var(--tgt-s);fill-opacity:.95;stroke:var(--tgt);stroke-width:2.5', 6))
    o.append(t(x5 + 14, y5 + 40, '1,542', 'b tb', 34))
    o.append(t(x5 + 14, y5 + 62, 'feed experiment', 'b', 15))
    o.append(t(x5 + 14, y5 + 81, 'past respondents + new', 'tm', 13))
    o.append(t(x5 + 14, y5 + 98, 'March recruits; each person', 'tm', 13))
    o.append(t(x5 + 14, y5 + 115, 'randomized, in both kinds', 'tm', 13))
    o.append(t(x5 + 14, y5 + 132, 'of circle', 'tm', 13))
    # the honest caveat, left-bottom inside treated half
    o.append(t(864, 428, 'Boxes nest by where people live.', 'b end', 14))
    o.append(t(864, 446, 'Surveyed and feed people are not', 'tm end', 13))
    o.append(t(864, 462, 'a subset of the 130M reached:', 'tm end', 13))
    o.append(t(864, 478, 'half live in cut-out circles.', 'tm end', 13))
    return o

# ------------------------------------------------------------------ C: shared time axis, height to scale
def opt_c():
    import datetime as dt
    D0, D1 = dt.date(2020, 8, 1), dt.date(2021, 5, 1)
    xa, xb = 120, 930
    X = lambda y, m, d=1: xa + (dt.date(y, m, d) - D0).days / (D1 - D0).days * (xb - xa)
    base, top = 432, 120
    H = lambda n: (base - top) * n / 130e6
    o = [t(24, 40, 'Big and long, small and short', 'b ser', 28),
         t(24, 64, 'width = calendar time, height = people reached by the ads, both to scale', 'tm', 15)]
    # y axis
    for v in (0, 50e6, 100e6, 130e6):
        yy = base - H(v)
        o.append(ln(xa - 6, yy, xb, yy, 'stroke:var(--rule);stroke-width:1'))
        o.append(t(xa - 10, yy + 5, '0' if v == 0 else f'{int(v/1e6)}M', 'tm end', 13))
    # campaign block
    x0, x1 = X(2020, 8, 19), X(2021, 1, 6)
    o.append(rect(x0, base - H(130e6), x1 - x0, H(130e6), f'fill:{BLUE};fill-opacity:.32;stroke:{BLUE};stroke-width:1.5', 2))
    cx = (x0 + x1) / 2
    o.append(t(cx, 190, 'Campaign evaluation', 'b mid', 24))
    o.append(t(cx, 246, '≈130,000,000', 'b mid', 44))
    o.append(t(cx, 272, 'reached · 22 states · Aug 19 – Jan 6', 'mid', 15))
    o.append(t(cx, 318, 'The platform chose who saw the ads.', 'b mid to', 18))
    o.append(t(cx, 344, 'We cut 40 districts&#8217; circles out of it.', 'mid', 15))
    # feed: to-scale hairline + magnifier
    f0, f1 = X(2021, 3, 1), X(2021, 5, 1)
    o.append(ln(f0, base - .5, f1, base - .5, 'stroke:var(--tgt);stroke-width:2'))
    mx, my, mr = (f0 + f1) / 2, 268, 66
    o.append(ln(mx, base - 2, mx, my + mr, 'stroke:var(--tgt);stroke-width:1.2;stroke-dasharray:3 3'))
    o.append(f'<circle cx="{mx:.1f}" cy="{my}" r="{mr}" style="fill:var(--card);stroke:var(--tgt);stroke-width:2"/>')
    # 1,542 dots grid inside magnifier
    n, cols, sp = 1542, 40, 2.6
    rows = math.ceil(n / cols)
    gx0, gy0 = mx - cols * sp / 2, my - rows * sp / 2
    for i in range(n):
        o.append(f'<circle cx="{gx0 + (i % cols) * sp:.1f}" cy="{gy0 + (i // cols) * sp:.1f}" r=".95" style="fill:var(--tgt)"/>')
    o.append(t(mx, 112, 'Feed experiment', 'b mid', 22))
    o.append(t(mx, 146, '1,542', 'b mid tb', 30))
    o.append(t(mx, 166, 'people analysed', 'mid', 13.5))
    o.append(t(mx, 188, 'We chose who saw the ads.', 'b mid tb', 15))
    o.append(t(f1 + 0, base + 62, 'to scale it is 0.004 px tall', 'tm end', 13))
    # axis
    o.append(ln(xa, base, xb, base, 'stroke:var(--ink);stroke-width:2'))
    MN = 'JFMAMJJASOND'
    for (yy, m) in [(2020, m) for m in range(8, 13)] + [(2021, m) for m in range(1, 6)]:
        o.append(ln(X(yy, m), base, X(yy, m), base + 6, 'stroke:var(--ink)'))
        if (yy, m) != (2021, 5):
            o.append(t((X(yy, m) + X(yy + (m == 12), m % 12 + 1)) / 2, base + 22, MN[m - 1], 'tm mid', 14))
    o.append(t((X(2020, 8) + X(2021, 1)) / 2, base + 44, '2020', 'b mid', 14))
    o.append(t((X(2021, 1) + X(2021, 5)) / 2, base + 44, '2021', 'b mid', 14))
    o.append(ln(X(2021, 1), base, X(2021, 1), base + 32, 'stroke:var(--ink)'))
    o.append(t(24, 528, 'Feed ads ran 2 weeks within Mar–Apr 2021 (block spans both months: exact dates not shown). Reached in feed: 2,119; analysed: 1,542.', 'tm', 11.5))
    return o

# ------------------------------------------------------------------ D: dials (what we changed)
def gauge(cx, cy, r, v, label, sub):
    """semicircle gauge, v in [0,1]: 0 = not ours (platform / MNM), 1 = ours."""
    o = []
    def pt(a, rr): return cx - rr * math.cos(a), cy - rr * math.sin(a)
    # left half orange, right half blue
    for (a0, a1, col) in ((0, math.pi / 2, 'var(--chp)'), (math.pi / 2, math.pi, 'var(--tgt)')):
        p0, p1 = pt(a0, r), pt(a1, r)
        o.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 0 1 {p1[0]:.1f},{p1[1]:.1f}" style="fill:none;stroke:{col};stroke-width:9;stroke-linecap:butt;stroke-opacity:.35"/>')
    a = v * math.pi
    nx, ny = pt(a, r - 4)
    o.append(f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" style="stroke:var(--ink);stroke-width:3.5"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="5" class="fk"/>')
    o.append(t(cx, cy + 24, label, 'b mid', 16))
    o.append(t(cx, cy + 42, sub, 'tm mid', 13))
    return o

def opt_d():
    o = [t(24, 40, 'What we changed', 'b ser', 28),
         t(24, 64, 'each dial: who controls this part of the design', 'tm', 15)]
    o.append(tag(860, 40, 'schematic'))
    # column headers
    gx = [330, 520, 710]
    for x, h in zip(gx, ['Ad content', 'Who sees the ads', 'Who is compared']):
        o.append(t(x, 104, h, 'b mid', 17))
    o.append(t(gx[0] - 76, 124, 'MNM / platform', 'to s12', 12) )
    o.append(t(gx[0] + 76, 124, 'us', 'tb end', 12))
    rows = [(224, 'Campaign evaluation', '≈130M reached', 'to',
             [(0.06, 'MNM', 'its persona ads'), (0.12, 'the platform', 'engagement optimised'), (0.95, 'us', '39 vs 40 districts')]),
            (420, 'Feed experiment', '1,542 people', 'tb',
             [(0.06, 'MNM', 'its best ads'), (0.85, 'us', 'our list; ~90% reached'), (0.95, 'us', 'person by person')])]
    for cy, name, big, lc, gs in rows:
        o.append(t(24, cy - 18, name, 'b', 21))
        o.append(t(24, cy + 16, big, f'b {lc}', 26))
        for x, (v, lab, sub) in zip(gx, gs):
            o += gauge(x, cy, 58, v, lab, sub)
    o.append(rect(800, 150, 140, 330, 'fill:var(--neu-s);stroke:none', 6))
    o.append(t(870, 200, 'One dial', 'b mid', 16))
    o.append(t(870, 220, 'moved:', 'b mid', 16))
    o.append(t(870, 252, 'who sees', 'mid', 15))
    o.append(t(870, 272, 'the ads.', 'mid', 15))
    o.append(t(870, 316, 'Same ads,', 'tm mid', 14))
    o.append(t(870, 334, 'same circles,', 'tm mid', 14))
    o.append(t(870, 352, 'same people', 'tm mid', 14))
    o.append(t(870, 370, 'pool.', 'tm mid', 14))
    o.append(t(24, 528, 'Dial positions are the author&#8217;s reading of the design, not measurements. Platform still delivers feed ads, to our list.', 'tm', 11.5))
    return o

# ------------------------------------------------------------------ E: log ruler
def opt_e():
    o = [t(24, 40, 'Five orders of magnitude apart', 'b ser', 28),
         t(24, 64, 'counts on a log scale; each tick is ×10', 'tm', 15)]
    xa, xb, ya = 70, 900, 300
    L = lambda n: xa + (math.log10(n) - 3) / 6 * (xb - xa)
    o.append(ln(xa, ya, xb, ya, 'stroke:var(--ink);stroke-width:2'))
    labs = {3: '1,000', 4: '10,000', 5: '100,000', 6: '1 million', 7: '10 million', 8: '100 million', 9: '1 billion'}
    for e, s in labs.items():
        x = xa + (e - 3) / 6 * (xb - xa)
        o.append(ln(x, ya - 6, x, ya + 6, 'stroke:var(--ink);stroke-width:1.5'))
        o.append(t(x, ya + 26, s, 'tm mid', 14))
    def mark(n, r, fill):
        o.append(f'<circle cx="{L(n):.1f}" cy="{ya}" r="{r}" style="fill:{fill}"/>')
    def lead(n, y0, y1):
        o.append(ln(L(n), y0, L(n), y1, 'stroke:var(--mut);stroke-width:1'))
    # campaign (above)
    mark(130e6, 8, 'var(--chp)'); lead(130e6, 200, ya - 10)
    o.append(t(L(130e6), 130, 'Campaign evaluation', 'b mid to', 18))
    o.append(t(L(130e6), 176, '≈130M', 'b mid to', 46))
    o.append(t(L(130e6), 196, 'reached', 'tm mid', 14))
    mark(45e6, 5, 'var(--mut)'); lead(45e6, ya + 34, 372)
    o.append(t(L(45e6), 392, '&gt;45M', 'b mid tm', 20))
    o.append(t(L(45e6), 410, 'actions (clicks, likes, comments)', 'tm mid', 13))
    # ours (below)
    mark(8253, 6, 'var(--ink)'); lead(8253, ya + 34, 388)
    o.append(t(L(8253) + 10, 380, '8,253', 'b', 22))
    o.append(t(L(8253) + 10, 398, 'surveyed in the circles', 'tm', 13))
    mark(2119, 4, 'var(--tgt)'); mark(1542, 7, 'var(--tgt)'); lead(1542, ya + 34, 424)
    o.append(t(L(1542) - 40, 442, 'Feed experiment', 'b tb', 18))
    o.append(t(L(1542) - 40, 476, '1,542', 'b tb', 32))
    o.append(t(L(1542) - 40, 494, 'people analysed (2,119 reached)', 'tm', 13))
    # the gap
    x0, x1 = L(1542), L(130e6)
    o.append(f'<path d="M{x0+30:.1f},{ya-46} H{x1-34:.1f}" style="fill:none;stroke:var(--ink);stroke-width:1.5" marker-end="url(#m00arr)"/>')
    o.append(t((x0 + x1) / 2, ya - 54, '× 84,000', 'b mid', 22))
    o.insert(0, '<defs><marker id="m00arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10z" class="fk"/></marker></defs>')
    o.append(t(936, 528, 'Orange = campaign counts (national, 22 states); blue = feed experiment. 8,253 = panel 5,201 + cross-section 3,052.', 'tm end', 11.5))
    return o

# ------------------------------------------------------------------ build
BUILD = [
 ('a', opt_a, 'Two maps side by side, same frame',
  'Left: the three study states with the national campaign as a faint blue wash, treated circles outlined green (campaign shows through) and control circles punched out white. Right: the same frame with no blue, every circle grey, and 1,542 person-dots mixed ads / no ads. A giant number and one sentence under each (&ldquo;the platform chose who&rdquo; in orange, &ldquo;we chose who&rdquo; in blue).',
  'Strongest &ldquo;same place, different design&rdquo; read; the maps are small at slide size (circles 2&ndash;7 px), so the numbers carry the scale. 130M is national while the map shows three states: the caption says &ldquo;nationally&rdquo;, but a sharp examiner may still ask.',
  'Circles: cities.csv (real). District arm: individual-for-balance.csv, aggregated to cluster (40/40 in file vs 39/40 in thesis). Outline: district shapefile dissolved by state (provenance unclear). Dots: count real, positions/arms schematic.', 'Built (this script). For the deck: export SVG/PNG; ~1 h to swap in the detailed maps from the other builders.'),
 ('b', opt_b, 'Nesting by place: India ⊃ 3 states ⊃ circles ⊃ surveyed ⊃ feed',
  'Nested boxes show where each number lives: the campaign wash over India (130M), the three study states, the circles split into kept (green, solid) and cut out (red, dashed), the 8,253 surveyed straddling both halves, and the 1,542 feed box overlapping the surveyed box but sticking out (new March recruits).',
  'Nesting is honest only by place: the surveyed and feed people are not a subset of the 130M reached (half live in cut-out circles). Drawing the inner boxes across the split, and saying so on the slide, avoids the misleading reading; a plain funnel (130M &rarr; 8,253 &rarr; 1,542) would mislead and I advise against it.',
  'Thesis Ch2 (130M, 39/40 districts, 5,201 + 3,052, 1,542; feed recruits from body text). Not to scale.', 'Built. Low effort to animate box by box in Beamer.'),
 ('c', opt_c, 'Shared time axis, height to scale (feed shown through a magnifier)',
  'Both designs on one Aug 2020 &ndash; Apr 2021 axis; width is calendar time, height is people reached, both to scale. The campaign is a tall blue block; the feed experiment is a hairline at Mar&ndash;Apr that would be 0.004 px tall, so a magnifier shows its 1,542 people as 1,542 dots.',
  '&ldquo;Big and long vs small and short&rdquo; reads in a second, and the magnifier is honest about the five orders of magnitude. Cost: no geography, so &ldquo;same circles&rdquo; and &ldquo;we compare only inside circles&rdquo; must be said aloud or shown on the next slide. Mixes reached (130M) with analysed (1,542) on one height scale; footnote gives 2,119 reached in feed.',
  'Thesis Ch2: campaign Aug 19 &ndash; Jan 6 in study states, 130M reached, feed Mar&ndash;Apr 2021, 2,119 reached, 1,542 analysed.', 'Built. Exact 2-week ad dates not in thesis; block spans Mar&ndash;Apr.'),
 ('d', opt_d, 'Dials: what we changed',
  'Each design is a row of three dials (ad content, who sees the ads, who is compared), from &ldquo;MNM / platform&rdquo; (orange) to &ldquo;us&rdquo; (blue). Content and comparison barely move between designs; only &ldquo;who sees the ads&rdquo; swings from the platform to us. Numbers sit beside each row.',
  'Ties directly to the ladder slide&rsquo;s point (who is treated differs) and to the deck&rsquo;s orange/blue meaning. It explains the difference, not the scale: the numbers are side labels. Dial positions are qualitative judgment, tagged schematic.',
  'Author&rsquo;s reading of Ch2 design; ~90% feed reach from thesis.', 'Built. Could replace the ladder slide&rsquo;s second half instead of the scale slide.'),
 ('e', opt_e, 'Log ruler: five orders of magnitude (non-map)',
  'One log axis from 1,000 to 1 billion with every real count on it: campaign reach (130M, orange) and actions (&gt;45M); 8,253 surveyed; feed experiment 1,542 analysed (2,119 reached, blue). An arrow labelled &times;84,000 spans 1,542 &rarr; 130M.',
  'Most precise about scale and puts every real count on one line; but log scales understate gaps for a lay audience, and it says nothing about who chose. Good as a backup slide or a build after A.',
  'Thesis Ch2 counts.', 'Built.'),
]

def main():
    head = open(INDEX, encoding='utf-8').read().split('<body>')[0] + '<body>'
    cards = []
    for k, fn, title, desc, why, src, eff in BUILD:
        s = frame(fn(), 'scale slide option ' + k.upper())
        art = (f'<article class="card wide"><div class="fig">{s}</div><h4><span class="pill">M00-S{k.upper()}</span>{k.upper()} · {title}</h4>'
               f'<p>{desc}</p><p class="why">{why}</p><dl><dt>Source</dt><dd>{src}</dd><dt>Effort</dt><dd>{eff}</dd></dl></article>')
        cards.append(art)
        with open(os.path.join(PREV, f'm00slide-{k}.html'), 'w', encoding='utf-8') as f:
            f.write(head + '<main style="padding:16px">' + art + '</main></body></html>')
    with open(os.path.join(PREV, 'm00slide-cards.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(cards))
    print('ok', collections.Counter(ASSIGN.values()))

if __name__ == '__main__':
    main()
