"""Shared map helper for the Ch3 malaria map slides (s16, s17, s18, s19). Not a figure itself.

Data (defense/data/derived/, written by defense/derive/mnm_geography.py):
  mnm_circles.csv      399 recruitment circles of 80 districts (lat, lng, rad_km) with each district's arm:
                       39 treated / 40 control; Balrampur (UP, treated) is 'drop', as in the thesis.
  mnm_states.geojson   state outlines dissolved from the Esri India district shapefile, simplified. Illustrative.
  22 campaign states: thesis ch2 fig:campaign_states note.
"""
import json, math
import house
from house import T

CAMPAIGN_STATES = {'Manipur', 'Assam', 'Andhra Pradesh', 'NCT of Delhi', 'Gujarat', 'Maharashtra', 'Meghalaya',
                   'Karnataka', 'Nagaland', 'Orissa', 'Rajasthan', 'Tamil Nadu', 'Tripura', 'West Bengal', 'Sikkim',
                   'Arunachal Pradesh', 'Mizoram', 'Bihar', 'Madhya Pradesh', 'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
STUDY = {'Uttar Pradesh', 'Chhatisgarh', 'Jharkhand'}
assert len(CAMPAIGN_STATES) == 22


# ---------------------------------------------------------------- data
def load_circles():
    """Circles (dicts with lng, lat, rad, disthash, grp in T / C / drop) and {disthash: 1 treated / 0 control}."""
    circles = house.read_csv('derived/mnm_circles.csv', 'mnm_geography.py')
    for c in circles:
        c['rad'] = float(c['rad_km']); c['lng'] = float(c['lng']); c['lat'] = float(c['lat'])
        c['grp'] = c['arm']
    grp = {c['disthash']: c['grp'] for c in circles}
    nt = sum(g == 'T' for g in grp.values()); nc = sum(g == 'C' for g in grp.values())
    assert (nt, nc) == (39, 40), (nt, nc)
    arm = {h: 0 if g == 'C' else 1 for h, g in grp.items()}      # Balrampur ('drop') was treated
    return circles, arm


def load_states(tol=0.02):
    feats = house.load_json('derived/mnm_states.geojson', 'mnm_geography.py')['features']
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
