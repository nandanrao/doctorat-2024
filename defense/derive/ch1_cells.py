"""Ch1 (slides 8, 9): realized cell prices and actual-vs-optimal allocation of the US validation study.

Reads (aggregates already, one row per cell; read-only):
  ~/Documents/survey-sampling-with-ads/us-production/data/derived/cell_costs.csv
  ~/Documents/survey-sampling-with-ads/us-production/data/derived/optimum_vs_actual.csv  (optimum_vs_actual.py)
Writes data/derived/ch1_cell_costs.csv, ch1_optimum_vs_actual.csv (+ .meta.json). Status: derived-raw (the thesis
reports the range and mean, not the per-cell values).
"""
import csv
import os
from _common import meta, need, out

SRC = os.path.expanduser('~/Documents/survey-sampling-with-ads/us-production/data/derived')
for src, name in (('cell_costs.csv', 'ch1_cell_costs.csv'), ('optimum_vs_actual.csv', 'ch1_optimum_vs_actual.csv')):
    rows = list(csv.DictReader(open(need(os.path.join(SRC, src)))))
    with open(out(name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    meta(name, __file__, [os.path.join(SRC, src)], len(rows), 'per-cell aggregates, copied unchanged')
