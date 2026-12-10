"""M00 scale slide, CAMPAIGN EVALUATION side: zoomed treated/control circle maps (options A-D).

Run with system python3 (stdlib only) + ogr2ogr on PATH:
    python3 -I gen/m00map.py
Writes gen/preview/m00map-{a,b,c,d}.html and gen/preview/m00map-cards.html (inline SVG; no raster assets).

Data (read-only):
  circles   ~/Documents/vlab-research/campaigns/output/cities.csv (399 circles, 80 districts; rad in km)
  treatment ~/Documents/vlab-research/campaigns/individual-for-balance.csv, aggregated to clusterid -> treatment
            (treatment is constant within every cluster: 40 treated / 40 control over 80 districts).
            Balrampur (UP, ff099f99, treated) is dropped as in the thesis (data_sources_processing_table.tex):
            final 79 = 39 treated / 40 control. Cross-checked by pixel-sampling Clusters.png at circle centres
            (79/80 agree, 0 disagree, Surguja unreadable).
  outline   India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp (Esri India ArcGIS Hub),
            dissolved to states with ogr2ogr. Boundaries are illustrative only.
  22 campaign states: thesis ch2 body.tex fig:campaign_states note.
Only per-cluster aggregates of the individual file are used; no IDs are read into memory beyond the csv row.
"""
import csv, json, math, os, subprocess, tempfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(HERE, 'preview')
ASSETS = os.path.join(HERE, '..', 'assets')
INDEX = os.path.join(HERE, '..', 'index.html')
CAMP = os.path.expanduser('~/Documents/vlab-research/campaigns')
SHP = os.path.join(CAMP, 'India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp')

# ---------------------------------------------------------------- data
circles = list(csv.DictReader(open(os.path.join(CAMP, 'output/cities.csv'))))
treat = {}
with open(os.path.join(CAMP, 'individual-for-balance.csv')) as f:
    for row in csv.DictReader(f):
        treat.setdefault(row['clusterid'], set()).add(row['treatment'])
assert all(len(v) == 1 for v in treat.values()), 'treatment varies within a cluster'
treat = {k: int(next(iter(v))) for k, v in treat.items()}
DROPPED = {'ff099f99'}  # Balrampur, Uttar Pradesh (treated) -- dropped in the thesis
for c in circles:
    c['rad'] = float(c['rad']); c['lng'] = float(c['lng']); c['lat'] = float(c['lat'])
    h = c['disthash']
    c['grp'] = 'drop' if h in DROPPED else ('T' if treat[h] == 1 else 'C')
dist_grp = {c['disthash']: c['grp'] for c in circles}
NT = sum(g == 'T' for g in dist_grp.values()); NC = sum(g == 'C' for g in dist_grp.values())
assert (NT, NC) == (39, 40), (NT, NC)
print(f'districts: {NT} treated / {NC} control / {len(DROPPED)} dropped; circles: {len(circles)}')

CAMPAIGN_STATES = {'Manipur', 'Assam', 'Andhra Pradesh', 'NCT of Delhi', 'Gujarat', 'Maharashtra', 'Meghalaya',
                   'Karnataka', 'Nagaland', 'Orissa', 'Rajasthan', 'Tamil Nadu', 'Tripura', 'West Bengal', 'Sikkim',
                   'Arunachal Pradesh', 'Mizoram', 'Bihar', 'Madhya Pradesh', 'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
STUDY = {'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
assert len(CAMPAIGN_STATES) == 22

def ogr(sql, tol):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'o.geojson')
        subprocess.run(['ogr2ogr', '-f', 'GeoJSON', out, SHP, '-dialect', 'sqlite', '-sql', sql,
                        '-lco', 'COORDINATE_PRECISION=3'], check=True, capture_output=True)
        return json.load(open(out))['features']

states = ogr("select statename, ST_SimplifyPreserveTopology(ST_Union(ST_Buffer(geometry,0.0005)),0.02) as geometry "
             "from Demographics_of_India group by statename", 0)
STATE_NAMES = {f['properties']['statename'] for f in states}
assert CAMPAIGN_STATES <= STATE_NAMES, CAMPAIGN_STATES - STATE_NAMES

def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    return [r for p in geom['coordinates'] for r in p]

# ---------------------------------------------------------------- projection
COS = math.cos(math.radians(24))
class Proj:
    """Equirectangular with cos(24N) x-scaling. Box (lng0,lat0)-(lng1,lat1) -> screen rect at (x,y) height h."""
    def __init__(self, lng0, lat0, lng1, lat1, x, y, h):
        self.lng0, self.lat1, self.x, self.y = lng0, lat1, x, y
        self.k = h / (lat1 - lat0)
        self.w = (lng1 - lng0) * COS * self.k; self.h = h
        self.box = (lng0, lat0, lng1, lat1)
    def __call__(self, lng, lat):
        return self.x + (lng - self.lng0) * COS * self.k, self.y + (self.lat1 - lat) * self.k
    def km(self, r):
        return r / 111.32 * self.k

def path(feats, P, dec=1):
    out = []
    for f in feats:
        for ring in rings(f['geometry']):
            xs = [q[0] for q in ring]; ys = [q[1] for q in ring]
            b = P.box
            if max(xs) < b[0] - .5 or min(xs) > b[2] + .5 or max(ys) < b[1] - .5 or min(ys) > b[3] + .5:
                continue
            pts = []
            for xy in ring:  # drop points that round to the previous one
                q = tuple(f'{v:.{dec}f}' for v in P(*xy))
                if not pts or q != pts[-1]:
                    pts.append(q)
            if len(pts) < 4:
                continue
            s = 'M' + 'L'.join(f'{x} {y}' for x, y in pts) + 'Z'
            out.append(s)
    return ''.join(out)

camp_f = [f for f in states if f['properties']['statename'] in CAMPAIGN_STATES]
other_f = [f for f in states if f['properties']['statename'] not in CAMPAIGN_STATES]
study_f = [f for f in states if f['properties']['statename'] in STUDY]

# ---------------------------------------------------------------- svg helpers
STYLE = """<style>
.m0blue{fill:light-dark(#1f4a6e,#3f78ab)}.m0blueS{stroke:light-dark(#1f4a6e,#3f78ab)}
.m0land{fill:var(--neu-s)}.m0edge2{stroke:var(--card);stroke-width:.7}.m0edge{fill:none;stroke:var(--card);stroke-width:.6}
.m0st{fill:none;stroke:var(--ink);stroke-width:1.4;stroke-opacity:.7}
.m0gr{stroke:light-dark(#1e9a48,#4cc26a)}.m0grF{fill:light-dark(#1e9a48,#4cc26a)}
.m0rd{stroke:light-dark(#c42f24,#ef6255)}.m0rdF{fill:light-dark(#c42f24,#ef6255)}
.m0hole{fill:var(--card)}
.m0big{font-size:44px;font-weight:700}.m0n{font-size:22px;font-weight:600}
</style>"""

def t(x, y, s, cls='', size=None, extra=''):
    st = f' style="font-size:{size}px"' if size else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}"{st} {extra}>{s}</text>'

def circ(c, P, r_add=0, cls='', extra=''):
    x, y = P(c['lng'], c['lat'])
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(P.km(c["rad"]) + r_add, 0.4):.2f}" class="{cls}" {extra}/>'

def circles_layer(P, mode, ring=2.6, only=None):
    """mode 'tc': treated = blue + green ring, control = hole + red dashed ring.
       'holes': control = plain hole (legacy look), treated untouched.
       'holesT': control = hole with thin mut outline, treated = thin green ring.
       Union outlines: stroke layer first, then fills on top so only the outer half of each stroke shows."""
    out = []
    T = [c for c in circles if c['grp'] == 'T']; C = [c for c in circles if c['grp'] == 'C']
    if mode == 'tc':
        out += [circ(c, P, 0, 'fn m0gr', f'stroke-width="{ring*2}"') for c in T]
        out += [circ(c, P, 0, 'fn m0rd', f'stroke-width="{ring*2}" stroke-dasharray="{ring*2:.1f} {ring*1.3:.1f}" style="stroke-linecap:butt"') for c in C]
        out += [circ(c, P, 0, 'm0blue') for c in T]
        out += [circ(c, P, 0, 'm0hole') for c in C]
    elif mode == 'holes':
        out += [circ(c, P, 0, 'm0hole') for c in C]
    elif mode == 'holesT':
        out += [circ(c, P, 0, 'fn m0gr', f'stroke-width="{ring*2}"') for c in T]
        out += [circ(c, P, 0, 'm0blue') for c in T]
        out += [circ(c, P, 0, 'fn sm', 'stroke-width="1.6"') for c in C]
        out += [circ(c, P, 0, 'm0hole') for c in C]
    return ''.join(out)

def base_map(P, clip_id, blue_op=1.0, other_op=1.0, edges=True, study_outline=True, dec=1):
    o = [f'<clipPath id="{clip_id}"><rect x="{P.x:.1f}" y="{P.y:.1f}" width="{P.w:.1f}" height="{P.h:.1f}"/></clipPath>',
         f'<g clip-path="url(#{clip_id})">',
         f'<path d="{path(other_f, P, dec)}" class="m0land{" m0edge2" if edges else ""}" fill-opacity="{other_op}"/>',
         f'<path d="{path(camp_f, P, dec)}" class="m0blue{" m0edge2" if edges else ""}" fill-opacity="{blue_op}"/>']
    if study_outline:
        o.append(f'<path d="{path(study_f, P, dec)}" class="m0st"/>')
    o.append('</g>')
    return ''.join(o)

def legend_items(x, y, size=17, gap=30, hole_label='40 districts cut out', t_label='39 districts: campaign on'):
    o = [f'<circle cx="{x+9}" cy="{y-6}" r="9" class="m0blue m0gr" stroke-width="3.5"/>',
         t(x + 26, y, t_label, '', size),
         f'<circle cx="{x+9}" cy="{y+gap-6}" r="9" class="m0hole m0rd" stroke-width="3.5" stroke-dasharray="5 3" style="stroke-linecap:butt"/>',
         t(x + 26, y + gap, hole_label, '', size)]
    return ''.join(o)

def note(x, y, s='boundaries are illustrative'):
    return t(x, y, s, 'tm', 11)

def svg(body, label, w=960, h=540):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{STYLE}{body}</svg>')

def zoom_lines(Pa, Pb, bx):
    """connector lines from a box on map Pa (geo box bx) to the frame of Pb."""
    x0, y0 = Pa(bx[0], bx[3]); x1, y1 = Pa(bx[2], bx[1])
    o = [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" class="fn sk w2"/>',
         f'<line x1="{x1:.1f}" y1="{y0:.1f}" x2="{Pb.x:.1f}" y2="{Pb.y:.1f}" class="sk w1" stroke-opacity=".5"/>',
         f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{Pb.x:.1f}" y2="{Pb.y+Pb.h:.1f}" class="sk w1" stroke-opacity=".5"/>']
    return ''.join(o)

ZB = (77.0, 18.7, 88.0, 30.6)  # zoom box: the three study states' circle extent (lng0, lat0, lng1, lat1)
INDIA = (68.0, 6.6, 97.5, 37.2)

def frame(P):
    return f'<rect x="{P.x:.1f}" y="{P.y:.1f}" width="{P.w:.1f}" height="{P.h:.1f}" class="fn sk w1"/>'

def state_labels(P, size=14):
    o = []
    for name, lng, lat in [('Uttar Pradesh', 79.2, 28.75), ('Jharkhand', 85.6, 22.7), ('Chhattisgarh', 81.9, 19.3)]:
        x, y = P(lng, lat)
        o.append(t(x, y, name, 'tc b mid', size, 'paint-order="stroke" stroke="var(--ink)" stroke-width="3" stroke-opacity=".55"'))
    return ''.join(o)

# ---------------------------------------------------------------- A: zoom inset
def opt_a():
    Pi = Proj(*INDIA, 14, 70, 360)
    Pz = Proj(*ZB, 345, 22, 486)
    b = [base_map(Pi, 'm00mapA-ci', blue_op=1, edges=False, study_outline=False, dec=0),
         base_map(Pz, 'm00mapA-cz', blue_op=.28, other_op=.6),
         f'<g clip-path="url(#m00mapA-cz)">{circles_layer(Pz, "tc", 2.0)}</g>',
         frame(Pz), state_labels(Pz),
         zoom_lines(Pi, Pz, ZB),
         t(14, 44, 'The campaign at scale', 'b', 20),
         t(14, 480, '130M', 'm0big', None, 'style="fill:light-dark(#1f4a6e,#6aa0d4)"'),
         t(134, 468, 'reached, 22 states', '', 16), t(134, 489, '3.6 impressions/user', 'tm', 16),
         legend_items(Pz.x + Pz.w + 18, 92, 17, 34, '40 cut out', '39 campaign on'),
         t(Pz.x + Pz.w + 18, 58, '79 districts', 'b', 19),
         t(Pz.x + Pz.w + 18, 200, 'We only compare', 'b', 18),
         t(Pz.x + Pz.w + 18, 222, 'inside the circles.', 'b', 18),
         t(Pz.x + Pz.w + 18, 252, 'Blue elsewhere is', 'tm', 15),
         t(Pz.x + Pz.w + 18, 270, 'the campaign, not', 'tm', 15),
         t(Pz.x + Pz.w + 18, 288, 'the study.', 'tm', 15),
         note(14, 532), t(Pz.x + Pz.w, 532, 'circles to scale', 'tm end', 11)]
    return svg(''.join(b), 'campaign evaluation: India map with zoom into the study circles')

# ---------------------------------------------------------------- B: three-frame build
def opt_b():
    H = 368; y = 64
    Pi = Proj(*INDIA, 4, y + 20, 330)
    Pz2 = Proj(*ZB, 318, y, H)
    Pz3 = Proj(*ZB, 640, y, H)
    b = [t(14, 36, '1', 'xl'), t(40, 36, 'the campaign', 'tm', 17),
         t(318, 36, '2', 'xl'), t(344, 36, 'zoom: three states', 'tm', 17),
         t(640, 36, '3', 'xl'), t(666, 36, 'what we compare', 'tm', 17),
         base_map(Pi, 'm00mapB-c1', edges=False, study_outline=False, dec=0),
         f'<rect x="{Pi(*ZB[:2])[0]:.1f}" y="{Pi(ZB[0], ZB[3])[1]:.1f}" width="{Pi(ZB[2],0)[0]-Pi(ZB[0],0)[0]:.1f}" height="{Pi(0,ZB[1])[1]-Pi(0,ZB[3])[1]:.1f}" class="fn sk w2" stroke-dasharray="4 3"/>',
         base_map(Pz2, 'm00mapB-c2'),
         f'<g clip-path="url(#m00mapB-c2)">{circles_layer(Pz2, "holes")}</g>', frame(Pz2),
         base_map(Pz3, 'm00mapB-c3', blue_op=.2, other_op=.6),
         f'<g clip-path="url(#m00mapB-c3)">{circles_layer(Pz3, "tc", 1.8)}</g>', frame(Pz3),
         t(4, 482, '130M', 'm0big', None, 'style="fill:light-dark(#1f4a6e,#6aa0d4)"'),
         t(4, 508, 'reached · 22 states · 3.6 impr./user', 'tm', 15),
         t(318, 466, 'blue = campaign;', '', 16), t(318, 486, 'control circles cut out', 'tm', 16),
         legend_items(640, 466, 16, 24, '40 cut out', '39 campaign on'),
         t(Pz3.x + Pz3.w, 470, '79', 'end b', 30), t(Pz3.x + Pz3.w, 490, 'districts', 'tm end', 14),
         note(4, 536), t(Pz3.x + Pz3.w, 536, 'circles to scale', 'tm end', 11)]
    return svg(''.join(b), 'campaign evaluation: three-step build from India to the study circles')

# ---------------------------------------------------------------- C: holes only, treated ringed
def opt_c():
    Pz = Proj(*ZB, 30, 18, 504)
    b = [base_map(Pz, 'm00mapC-cz'),
         f'<g clip-path="url(#m00mapC-cz)">{circles_layer(Pz, "holesT", 1.7)}</g>',
         frame(Pz), state_labels(Pz),
         t(Pz.x + Pz.w + 34, 74, '130M', 'm0big', None, 'style="fill:light-dark(#1f4a6e,#6aa0d4)"'),
         t(Pz.x + Pz.w + 34, 102, 'reached in 22 states, 3.6 impressions each', 'tm', 16),
         f'<line x1="{Pz.x+Pz.w+34}" y1="128" x2="930" y2="128" class="sm w1"/>',
         t(Pz.x + Pz.w + 34, 174, '79 districts', 'm0n'),
         f'<circle cx="{Pz.x+Pz.w+46}" cy="205" r="11" class="m0blue m0gr" stroke-width="3"/>',
         t(Pz.x + Pz.w + 66, 212, '39 · campaign on (treated)', '', 18),
         f'<circle cx="{Pz.x+Pz.w+46}" cy="243" r="11" class="m0hole sm" stroke-width="1.6"/>',
         t(Pz.x + Pz.w + 66, 250, '40 · cut out (control)', '', 18),
         t(Pz.x + Pz.w + 34, 320, 'Treatment is the blue', 'b', 22),
         t(Pz.x + Pz.w + 34, 348, 'inside the green rings,', 'b', 22),
         t(Pz.x + Pz.w + 34, 376, 'not all of blue.', 'b', 22),
         note(30, 536), t(Pz.x + Pz.w, 536, 'circles to scale', 'tm end', 11)]
    return svg(''.join(b), 'campaign evaluation: legacy blue map zoomed, holes for control, green rings for treated')

# ---------------------------------------------------------------- D: spotlight + lens
def pick_lens(half=0.85):
    """Lens centre (geo) maximising min(treated area, control area) inside a +-half deg box, with both
    groups' largest circles well apart (so the labels do not collide)."""
    best = None
    for i in range(0, 90):
        for j in range(0, 100):
            lng = 77.8 + i * 0.1; lat = 19.5 + j * 0.1
            inb = [c for c in circles if c['grp'] in 'TC' and abs(c['lng'] - lng) < half * .8 and abs(c['lat'] - lat) < half * .8]
            aT = sum(c['rad'] ** 2 for c in inb if c['grp'] == 'T'); aC = sum(c['rad'] ** 2 for c in inb if c['grp'] == 'C')
            if not aT or not aC:
                continue
            bT = max((c for c in inb if c['grp'] == 'T'), key=lambda c: c['rad'])
            bC = max((c for c in inb if c['grp'] == 'C'), key=lambda c: c['rad'])
            if math.hypot((bT['lng'] - bC['lng']) * COS, bT['lat'] - bC['lat']) < half * .7:
                continue
            sc = min(aT, aC)
            if best is None or sc > best[0]:
                best = (sc, lng, lat)
    _, lng, lat = best
    return (lng - half / COS, lat - half, lng + half / COS, lat + half)
LENS = pick_lens()

def opt_d():
    Pz = Proj(*ZB, 24, 18, 504)
    mask = (f'<mask id="m00mapD-m"><rect x="{Pz.x}" y="{Pz.y}" width="{Pz.w:.1f}" height="{Pz.h}" fill="white"/>'
            + ''.join(circ(c, Pz, 0, '', 'fill="black"') for c in circles if c['grp'] in 'TC') + '</mask>')
    b = [base_map(Pz, 'm00mapD-cz'),
         mask,
         # dim everything outside the circles
         f'<rect x="{Pz.x}" y="{Pz.y}" width="{Pz.w:.1f}" height="{Pz.h}" fill="var(--card)" fill-opacity=".86" mask="url(#m00mapD-m)"/>',
         f'<g clip-path="url(#m00mapD-cz)">{circles_layer(Pz, "tc", 1.5)}</g>', frame(Pz), state_labels(Pz, 13)]
    # lens
    lx0, ly0 = Pz(LENS[0], LENS[3]); lx1, ly1 = Pz(LENS[2], LENS[1])
    lcx, lcy = (lx0 + lx1) / 2, (ly0 + ly1) / 2; lr0 = max(lx1 - lx0, ly1 - ly0) / 2 * 1.05
    R = 150; CX, CY = 640, 250
    s = R / lr0
    clng = LENS[0] + (LENS[2] - LENS[0]) / 2; clat = LENS[1] + (LENS[3] - LENS[1]) / 2
    kz = Pz.k * s
    Pl = Proj(clng - R / (COS * kz), clat - R / kz, clng + R / (COS * kz), clat + R / kz, CX - R, CY - R, 2 * R)
    lensmask = (f'<mask id="m00mapD-lm"><rect x="{Pl.x:.1f}" y="{Pl.y:.1f}" width="{Pl.w:.1f}" height="{Pl.h:.1f}" fill="white"/>'
                + ''.join(circ(c, Pl, 0, '', 'fill="black"') for c in circles if c['grp'] in 'TC') + '</mask>')
    b += [f'<line x1="{lcx:.1f}" y1="{lcy-lr0:.1f}" x2="{CX:.1f}" y2="{CY-R:.1f}" class="sk w1" stroke-opacity=".5"/>',
          f'<line x1="{lcx:.1f}" y1="{lcy+lr0:.1f}" x2="{CX:.1f}" y2="{CY+R:.1f}" class="sk w1" stroke-opacity=".5"/>',
          f'<circle cx="{lcx:.1f}" cy="{lcy:.1f}" r="{lr0:.1f}" class="fn sk w2"/>',
          f'<clipPath id="m00mapD-lc"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath>',
          f'<circle cx="{CX}" cy="{CY}" r="{R}" class="fc"/>',
          lensmask,
          f'<g clip-path="url(#m00mapD-lc)">',
          base_map(Pl, 'm00mapD-lr', dec=1).replace('m00mapD-lr', 'm00mapD-lr'),
          f'<rect x="{Pl.x:.1f}" y="{Pl.y:.1f}" width="{Pl.w:.1f}" height="{Pl.h:.1f}" fill="var(--card)" fill-opacity=".86" mask="url(#m00mapD-lm)"/>',
          circles_layer(Pl, 'tc', 3.0), '</g>',
          f'<circle cx="{CX}" cy="{CY}" r="{R}" class="fn sk w3"/>']
    # lens annotations: label the biggest treated and control circle near the lens centre
    def inlens(c):
        x, y = Pl(c['lng'], c['lat']); return math.hypot(x - CX, y - CY) < R * 0.7
    bigT = max((c for c in circles if c['grp'] == 'T' and inlens(c)), key=lambda c: c['rad'])
    bigC = max((c for c in circles if c['grp'] == 'C' and inlens(c)), key=lambda c: c['rad'])
    halo = 'paint-order="stroke" stroke="var(--card)" stroke-width="5" stroke-linejoin="round"'
    for c, lab in [(bigT, 'campaign on'), (bigC, 'cut out')]:
        x, y = Pl(c['lng'], c['lat']); r = Pl.km(c['rad'])
        above = y > CY
        b.append(t(x, y - r - 9 if above else y + r + 20, lab, 'b mid', 16, halo))
    RX = CX + R + 26
    b += [t(RX, 130, '79 districts', 'm0n'),
          legend_items(RX, 168, 18, 34, '40 cut out', '39 campaign on'),
          t(RX, 262, 'Only the lit circles', 'b', 19), t(RX, 286, 'are compared.', 'b', 19),
          t(24 + Pz.w + 30, 470, '130M', 'm0big', None, 'style="fill:light-dark(#1f4a6e,#6aa0d4)"'),
          t(24 + Pz.w + 150, 458, 'reached nationally, 22 states', '', 16),
          t(24 + Pz.w + 150, 480, '3.6 impressions per user', 'tm', 16),
          t(24 + Pz.w + 30, 504, 'the faded blue: campaign running, not the study', 'tm', 15),
          note(24, 536), t(936, 536, f'circles to scale; lens {s:.1f}× ', 'tm end', 11)]
    return svg(''.join(b), 'campaign evaluation: everything outside the circles dimmed, with a magnifier lens')

# ---------------------------------------------------------------- cards
CARDS = [
    ('a', opt_a, 'A · Zoom inset: the campaign at scale, then the circles',
     'Left: the national campaign in legacy dark blue across the 22 states with &ldquo;130M reached&rdquo;. A zoom box over the three study states opens into a right-hand panel where blue fades to a wash and only the 79 district circles carry colour: treated circles keep the campaign (blue with a solid green ring), control circles are punched-out holes with a dashed red ring.',
     'Keeps the loved &ldquo;campaign at scale&rdquo; image and fixes the misreading in one frame. Cost: the left India is small (it is context, not data), and many circles are only a few pixels wide at true scale.'),
    ('b', opt_b, 'B · Three-frame build (click 1 / 2 / 3)',
     'Frame 1: blue India + 130M. Frame 2: the same map zoomed to the three states, legacy look (blue with holes). Frame 3: blue fades, circles recoloured (treated = blue + green ring, control = hole + red dashed ring). On the slide each frame would fill the slide in turn; here they sit side by side.',
     'Most faithful to the agreed build and lets the speaker say &ldquo;this is not the study&rdquo; at the exact moment of frame 3. Side by side the frames are small; as true overlays they need three Beamer overlays (one SVG/PNG each).'),
    ('c', opt_c, 'C · Holes only, treated ringed',
     'The beloved blue-with-holes map, zoomed so holes are visible; no fading. Treated circles get a thin green ring so the treatment group is visibly &ldquo;the blue inside the green rings&rdquo;. Control holes get a thin grey edge. Big type on the right carries all numbers and the one sentence.',
     'Least change to the author&rsquo;s figure; but blue still dominates the slide, so the sentence on the right does the work the picture does not. Green rings on navy are thin; colour-blind viewers see them as rings, which is enough (holes vs rings).'),
    ('d', opt_d, 'D · Spotlight + magnifier',
     'Everything outside the circles is dimmed to a faint wash, so the eye lands only on the 79 lit districts; a magnifier lens (placed where both groups sit side by side) shows a few treated (blue, green ring) and control (hole, red dashed ring) circles at a readable size. The 130M sits underneath as &ldquo;the faded blue&rdquo;.',
     'Solves the &ldquo;treatment looks like everything&rdquo; problem by contrast rather than by words, and the lens fixes the tiny-circle problem. Busiest of the four; the lens location is a choice (picked by the script to show one large treated and one large control circle together).'),
]
SRC = ('Circles: <code>vlab-research/campaigns/output/cities.csv</code> (399 circles, real lat/lng/radius km). '
       'Treatment: per-cluster aggregate of <code>individual-for-balance.csv</code> (constant within cluster; 40/40 of 80), '
       'Balrampur UP (treated) dropped per thesis &rarr; 39/40; agrees with pixel colours of <code>Clusters.png</code> for 79/80 '
       'districts (1 unreadable, 0 disagree). Outline: Esri India <code>Demographics_of_India.shp</code> dissolved with ogr2ogr '
       '(illustrative). 22 states: thesis fig. campaign_states note. 130M, 3.6: thesis ch2 &sect;conclusion / &sect;campaign. '
       'Script <code>gen/m00map.py</code>.')
EFF = {'a': 'Built (inline SVG). For Beamer: export SVG &rarr; PDF.',
       'b': 'Built as one SVG; splitting into three overlay SVGs for Beamer is about 1 h.',
       'c': 'Built (inline SVG).',
       'd': 'Built (inline SVG); lens position tunable.'}

head = open(INDEX, encoding='utf-8').read().split('<body>')[0] + '<body>'
cards = []
for key, fn, title, what, why in CARDS:
    s = fn()
    card = (f'<article class="card wide"><div class="fig">{s}</div><h4>{title}</h4><p>{what}</p>'
            f'<p class="why">{why}</p><dl><dt>Source</dt><dd>{SRC}</dd><dt>Effort</dt><dd>{EFF[key]}</dd></dl></article>')
    cards.append(card)
    open(os.path.join(PREV, f'm00map-{key}.html'), 'w').write(head + '<main><div class="grid">' + card + '</div></main></body></html>')
open(os.path.join(PREV, 'm00map-cards.html'), 'w').write('\n'.join(cards) + '\n')
print('wrote', len(cards), 'cards')
