"""Slide 13: advertising cost per newly recruited respondent across vlab studies.

Reads ~/Documents/vlab-research/vlab.digital/scripts/data/ad-cost.json (CLAIMS.md C-091, VERIFIED, read-only production
DB). Keeps only the distribution summary (percentiles, min, max, number of studies, as-of date): no per-study values.
Writes data/derived/vlab_ad_cost.json (+ .meta.json). Status: not-in-thesis (context). vlab.digital's rule: never present
this as a price.
"""
import json
import os
from _common import meta, need, out

SRC = os.path.expanduser('~/Documents/vlab-research/vlab.digital/scripts/data/ad-cost.json')
a = json.load(open(need(SRC)))
keep = dict(as_of=a.get('as_of'), n_studies=a['population']['n_studies'], population=a['population'],
            percentiles=a['percentiles'], min=a['min'], max=a['max'])
json.dump(keep, open(out('vlab_ad_cost.json'), 'w'), indent=1)
meta('vlab_ad_cost.json', __file__, [SRC], 1, 'percentiles / min / max only')
