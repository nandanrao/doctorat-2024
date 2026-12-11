"""Ch2 maps (slides 16-19, 22): recruitment circles with each district's arm, and simplified state outlines.

Reads (read-only):
  ~/Documents/vlab-research/campaigns/output/cities.csv            399 circles, 80 districts (lat, lng, rad in km)
  ~/Documents/vlab-research/campaigns/individual-for-balance.csv   INDIVIDUAL-LEVEL: only (clusterid, treatment) are
                                                                   read, aggregated to one arm and one count per district
  .../India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp   (Esri India, via ogr2ogr)
Writes data/derived/:
  mnm_circles.csv          id, disthash, district, state, lat, lng, rad_km, lookalike, arm (T / C / drop)
                           Balrampur (UP, ff099f99, treated) is 'drop', as in the thesis -> 39 T / 40 C districts.
  mnm_district_n.csv       disthash, arm, n_balance (rows per district in individual-for-balance.csv: the Jul-Sep 2020
                           baseline respondents; used only as a proxy to spread the 1,542 feed dots, slide 17)
  mnm_states.geojson       states dissolved from the district shapefile, simplified (tolerance 0.02 deg), 3 decimals.
                           Boundaries are illustrative.
"""
import csv
import json
import os
import subprocess
import tempfile
from _common import meta, need, out

CAMP = os.path.expanduser('~/Documents/vlab-research/campaigns')
CITIES = need(os.path.join(CAMP, 'output/cities.csv'))
BAL = need(os.path.join(CAMP, 'individual-for-balance.csv'))
SHP = need(os.path.join(CAMP, 'India_MNM/Geography/Districts+Demographics_India/Demographics_of_India.shp'))
DROPPED = {'ff099f99'}

arm, n = {}, {}
with open(BAL) as f:
    for row in csv.DictReader(f):
        arm.setdefault(row['clusterid'], set()).add(row['treatment'])
        n[row['clusterid']] = n.get(row['clusterid'], 0) + 1
assert all(len(v) == 1 for v in arm.values()), 'treatment varies within a district'
arm = {k: int(next(iter(v))) for k, v in arm.items()}

circles = list(csv.DictReader(open(CITIES)))
rows = []
for c in circles:
    h = c['disthash']
    g = 'drop' if h in DROPPED else ('T' if arm[h] == 1 else 'C')
    rows.append(dict(id=c['id'], disthash=h, district=c['distname'], state=c['state'], lat=c['lat'], lng=c['lng'],
                     rad_km=c['rad'], lookalike=c['include_audience'], arm=g))
grp = {r['disthash']: r['arm'] for r in rows}
assert (sum(g == 'T' for g in grp.values()), sum(g == 'C' for g in grp.values())) == (39, 40)
with open(out('mnm_circles.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
meta('mnm_circles.csv', __file__, [CITIES, BAL], len(rows), 'arm aggregated per district; Balrampur dropped')

with open(out('mnm_district_n.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['disthash', 'arm', 'n_balance'])
    for h in sorted(n):
        w.writerow([h, grp.get(h, 'T' if arm[h] else 'C'), n[h]])
meta('mnm_district_n.csv', __file__, [BAL], len(n), 'respondent counts per district (aggregate)')

tmp = os.path.join(tempfile.mkdtemp(), 'states.geojson')
subprocess.run(['ogr2ogr', '-f', 'GeoJSON', tmp, SHP, '-dialect', 'sqlite', '-sql',
                'select statename, ST_SimplifyPreserveTopology(ST_Union(ST_Buffer(geometry,0.0005)),0.02) '
                'as geometry from Demographics_of_India group by statename', '-lco', 'COORDINATE_PRECISION=3'],
               check=True, capture_output=True)
g = json.load(open(tmp))
json.dump(g, open(out('mnm_states.geojson'), 'w'))
meta('mnm_states.geojson', __file__, [SHP], len(g['features']), 'dissolved by state, simplified 0.02 deg; illustrative')
