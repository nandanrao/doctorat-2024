"""Ch1 (slide 10): MAD against benchmarks as recruitment proceeds.

Reads defense/data/mad/{outcome_mad_by_n,strata_demo_mad_by_n}.csv: values read off the thesis figures
(B.10 exactly from its vector paths; 2.4 digitized from the PNG, +-0.05 pp). Writes data/derived/ch1_mad_outcome.csv
and ch1_mad_strata_demo.csv (+ .meta.json). Status: digitized.
"""
import os
import shutil
from _common import DATA, meta, need, out

for src, name, how in (('outcome_mad_by_n.csv', 'ch1_mad_outcome.csv', 'thesis Fig. B.10, read from vector paths'),
                       ('strata_demo_mad_by_n.csv', 'ch1_mad_strata_demo.csv', 'thesis Fig. 2.4, digitized from PNG (+-0.05 pp)')):
    p = need(os.path.join(DATA, 'mad', src))
    shutil.copyfile(p, out(name))
    meta(name, __file__, [p], sum(1 for _ in open(p)) - 1, how)
