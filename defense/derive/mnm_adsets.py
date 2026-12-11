"""Ch3 per-ad-set recruitment costs, January 2021 cross-section round (slide 21b).

Run: uv run --no-project python defense/derive/mnm_adsets.py

Reads (read-only): ~/Documents/vlab-research/campaigns/meta-analysis-data/mnm-jan-2021
  Meta Insights per ad set, lifetime from 2021-01-07: 160 ad sets = 80 districts x {broad ("vlab-<hash>"),
  lookalike ("vlab-<hash>-kutcha")}. No individual-level data.
Writes data/derived/mnm_adset_costs.csv:
  disthash, adset (broad | lookalike), spend_inr, conversations (onsite_conversion.messaging_conversation_started_7d),
  cpm_inr, inr_per_conversation
Note: per conversation started, not per completed respondent; respondents carry no ad-set attribution in the
cross-section data (stratumid = district), so a cost per dwelling stratum cannot be computed.
"""
import csv
import json
import os
from _common import meta, need, out

SRC = need(os.path.expanduser('~/Documents/vlab-research/campaigns/meta-analysis-data/mnm-jan-2021'))
d = json.load(open(SRC))
assert len(d) == 160
rows = []
for k, v in d.items():
    h = k.split('-')[1]
    kind = 'lookalike' if k.endswith('-kutcha') else 'broad'
    conv = sum(float(a['value']) for a in v.get('actions', [])
               if a['action_type'] == 'onsite_conversion.messaging_conversation_started_7d')
    sp = float(v['spend'])
    rows.append((h, kind, round(sp, 2), int(conv), round(float(v['cpm']), 3), round(sp / conv, 3) if conv else ''))
rows.sort()
with open(out('mnm_adset_costs.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['disthash', 'adset', 'spend_inr', 'conversations', 'cpm_inr', 'inr_per_conversation'])
    w.writerows(rows)
meta('mnm_adset_costs.csv', __file__, [SRC], len(rows), 'Meta Insights per ad set, Jan 2021 round; per conversation started')
