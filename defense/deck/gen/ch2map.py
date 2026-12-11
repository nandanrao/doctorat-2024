"""Shared map helper for the Ch2 malaria map slides (s16, s17, s18, s19). Not a figure itself.

Data (read-only; same sources as defense/viz-brainstorm/gen/m00map.py, m00feed.py, m00slide.py):
  circles    ~/Documents/vlab-research/campaigns/output/cities.csv (399 circles, 80 districts; rad in km)
  arm        ~/Documents/vlab-research/campaigns/individual-for-balance.csv, aggregated to clusterid -> treatment
             (constant within cluster: 40 treated / 40 control). Balrampur (UP, ff099f99, treated) dropped as in
             the thesis (data_sources_processing_table.tex) -> 39 treated / 40 control = 79 districts.
             Only the (clusterid, treatment) columns are read; no IDs are kept.
  outline    India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp (Esri India, ArcGIS Hub),
             dissolved to states with ogr2ogr and simplified. Boundaries are illustrative only.
  22 campaign states: thesis ch2 fig:campaign_states note.
Geometry is simplified (ST_SimplifyPreserveTopology) and coordinates rounded to 0.1 px, so each map PDF stays
well under 1.5 MB.
"""
import csv, json, math, os, subprocess, tempfile
from house import T

CAMP = os.path.expanduser('~/Documents/vlab-research/campaigns')
SHP = os.path.join(CAMP, 'India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp')
DROPPED = {'ff099f99'}  # Balrampur, Uttar Pradesh (treated): dropped in the thesis

CAMPAIGN_STATES = {'Manipur', 'Assam', 'Andhra Pradesh', 'NCT of Delhi', 'Gujarat', 'Maharashtra', 'Meghalaya',
                   'Karnataka', 'Nagaland', 'Orissa', 'Rajasthan', 'Tamil Nadu', 'Tripura', 'West Bengal', 'Sikkim',
                   'Arunachal Pradesh', 'Mizoram', 'Bihar', 'Madhya Pradesh', 'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
STUDY = {'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
assert len(CAMPAIGN_STATES) == 22


# ---------------------------------------------------------------- data
def load_circles():
    circles = list(csv.DictReader(open(os.path.join(CAMP, 'output/cities.csv'))))
    arm = {}
    with open(os.path.join(CAMP, 'individual-for-balance.csv')) as f:
        for row in csv.DictReader(f):
            arm.setdefault(row['clusterid'], set()).add(row['treatment'])
    assert all(len(v) == 1 for v in arm.values()), 'treatment varies within a cluster'
    arm = {k: int(next(iter(v))) for k, v in arm.items()}
    for c in circles:
        c['rad'] = float(c['rad']); c['lng'] = float(c['lng']); c['lat'] = float(c['lat'])
        h = c['disthash']
        c['grp'] = 'drop' if h in DROPPED else ('T' if arm[h] == 1 else 'C')
    grp = {c['disthash']: c['grp'] for c in circles}
    nt = sum(g == 'T' for g in grp.values()); nc = sum(g == 'C' for g in grp.values())
    assert (nt, nc) == (39, 40), (nt, nc)
    return circles, arm


def load_states(tol=0.02):
    cache = os.path.join(tempfile.gettempdir(), f'defense-ch2-states-{tol}.geojson')
    if not os.path.exists(cache):
        tmp = cache + '.part.geojson'
        subprocess.run(['ogr2ogr', '-f', 'GeoJSON', tmp, SHP, '-dialect', 'sqlite', '-sql',
                        f'select statename, ST_SimplifyPreserveTopology(ST_Union(ST_Buffer(geometry,0.0005)),{tol}) '
                        'as geometry from Demographics_of_India group by statename',
                        '-lco', 'COORDINATE_PRECISION=3'], check=True, capture_output=True)
        os.replace(tmp, cache)
    feats = json.load(open(cache))['features']
    names = {f['properties']['statename'] for f in feats}
    assert CAMPAIGN_STATES <= names, CAMPAIGN_STATES - names
    return feats


def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    return [r for p in geom['coordinates'] for r in p]


# ---------------------------------------------------------------- projection
COS = math.cos(math.radians(24))


class Proj:
    """Plate carree with x scaled by cos(24 N). Geo box (lng0, lat0, lng1, lat1) -> screen rect at (x, y), height h."""
    def __init__(self, lng0, lat0, lng1, lat1, x, y, h):
        self.lng0, self.lat1, self.x, self.y = lng0, lat1, x, y
        self.k = h / (lat1 - lat0)
        self.w = (lng1 - lng0) * COS * self.k
        self.h = h
        self.box = (lng0, lat0, lng1, lat1)

    def __call__(self, lng, lat):
        return self.x + (lng - self.lng0) * COS * self.k, self.y + (self.lat1 - lat) * self.k

    def km(self, r):
        return r / 111.32 * self.k


def path(feats, P, dec=1):
    out = []
    b = P.box
    for f in feats:
        for ring in rings(f['geometry']):
            xs = [q[0] for q in ring]; ys = [q[1] for q in ring]
            if max(xs) < b[0] - .5 or min(xs) > b[2] + .5 or max(ys) < b[1] - .5 or min(ys) > b[3] + .5:
                continue
            pts = []
            for xy in ring:
                q = tuple(f'{v:.{dec}f}' for v in P(*xy))
                if not pts or q != pts[-1]:
                    pts.append(q)
            if len(pts) < 4:
                continue
            out.append('M' + 'L'.join(f'{x} {y}' for x, y in pts) + 'Z')
    return ''.join(out)


def clip(f, P, cid):
    """Open a clipped group on Fig f for map P; close with f.raw('</g>')."""
    f.raw(f'<clipPath id="{cid}"><rect x="{P.x:.1f}" y="{P.y:.1f}" width="{P.w:.1f}" height="{P.h:.1f}"/></clipPath>'
          f'<g clip-path="url(#{cid})">')


def circle_svg(c, P, fill='none', stroke='none', sw=0, rmin=0.8, r_add=0.0):
    x, y = P(c['lng'], c['lat'])
    r = max(P.km(c['rad']) + r_add, rmin)
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}"/>')


def halo_text(f, x, y, s, size='tick', color=None, anchor='middle', weight='normal'):
    """Text with a paper-coloured halo so it reads over map fills."""
    f.text(x, y, s, size=size, color=color or T.mut, anchor=anchor, weight=weight,
           extra=f'paint-order="stroke" stroke="{T.bg}" stroke-width="5" stroke-linejoin="round"')


STATE_LABELS = [('Uttar Pradesh', 83.5, 28.75), ('Jharkhand', 86.0, 24.75), ('Chhattisgarh', 81.6, 19.9)]
