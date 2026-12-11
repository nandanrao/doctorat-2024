"""Ch2 district aggregates (slides 22, 23, 24).

Run: uv run --no-project --with pandas python defense/derive/mnm_districts.py

Reads (read-only), under ~/Documents/malaria-no-more/analysis/analysis/data/:
  raw/ma.csv                          one row per district as run (80): price and scoping dwelling mix
  raw/final-clusters.csv              the 80 study districts
  final/responses/malaria-no-more.csv INDIVIDUAL-LEVEL panel responses: only per-district/per-period aggregates and
                                      per-wave first-response dates are written
  final/responses/MNM.csv             INDIVIDUAL-LEVEL cross-section responses: first-response date per form only
Writes data/derived/:
  mnm_district_price_mix.csv          disthash, cost_per_completion (INR, scoping), kutchas (non-solid share), audienced,
                                      malaria / malaria_now (scoping: share reporting household malaria in the
                                      last 5 years / 2 weeks; thesis Table districts_balance)
  mnm_kutcha_by_district_month.csv    period (jul / aug 2020), district, kutcha_share, n  (baseline wave 0, first
                                      response per respondent; raw, before the thesis cleaning; status derived-raw)
  mnm_wave_dates.csv                  source, wave_or_form, first_response (UTC date), n_responses
"""
import csv
import os
import pandas as pd
from _common import meta, need, out

SRC = os.path.expanduser('~/Documents/malaria-no-more/analysis/analysis/data')
MA = need(os.path.join(SRC, 'raw/ma.csv'))
FC = need(os.path.join(SRC, 'raw/final-clusters.csv'))
PANEL = need(os.path.join(SRC, 'final/responses/malaria-no-more.csv'))
XS = need(os.path.join(SRC, 'final/responses/MNM.csv'))

ma = pd.read_csv(MA)[['disthash', 'cost_per_completion', 'kutchas', 'audienced', 'malaria', 'malaria_now']]
assert len(ma) == 80
ma.to_csv(out('mnm_district_price_mix.csv'), index=False)
meta('mnm_district_price_mix.csv', __file__, [MA], len(ma), 'district-level columns only')

d = pd.read_csv(PANEL, low_memory=False)
fc = set(pd.read_csv(FC).disthash)
d['t'] = pd.to_datetime(d.survey_start_time, utc=True, format='mixed')
b = d[(d.wave == 0) & d.clusterid.isin(fc)].dropna(subset=['dwelling'])
b = b.sort_values('t').drop_duplicates('userid')
b['kutcha'] = b.dwelling.str.startswith('Kutcha')
b['period'] = None
b.loc[b.t < '2020-08-01', 'period'] = 'jul'
b.loc[(b.t >= '2020-08-01') & (b.t < '2020-09-01'), 'period'] = 'aug'
g = b.dropna(subset=['period']).groupby(['period', 'clusterid']).kutcha.agg(['mean', 'size']).reset_index()
g = g.rename(columns={'clusterid': 'district', 'mean': 'kutcha_share', 'size': 'n'})
g.to_csv(out('mnm_kutcha_by_district_month.csv'), index=False)
meta('mnm_kutcha_by_district_month.csv', __file__, [PANEL, FC], len(g),
     'baseline wave 0, first response per respondent, 80 study districts; raw (pre-cleaning)')

rows = []
for w, grp in d.groupby('wave'):
    rows.append(('panel', f'wave {int(w)}', grp.t.min().date().isoformat(), len(grp)))
x = pd.read_csv(XS, low_memory=False, usecols=['shortcode', 'survey_start_time'])
x['t'] = pd.to_datetime(x.survey_start_time, utc=True, format='mixed')
for s, grp in x.groupby('shortcode'):
    rows.append(('cross-section', s, grp.t.min().date().isoformat(), len(grp)))
with open(out('mnm_wave_dates.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['source', 'wave_or_form', 'first_response', 'n_responses'])
    w.writerows(rows)
meta('mnm_wave_dates.csv', __file__, [PANEL, XS], len(rows), 'first response date per wave / form (UTC)')
