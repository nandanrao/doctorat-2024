"""Ch1: our MAD next to the prior literature, each on that paper's own metric (Goel 2015 median; Pew 2018
question-averaged; Yeager 2011 non-demographics, modal category).

Reads survey-sampling-with-ads/analysis-r/output/literature_comparison.csv (14_literature_comparison.R: published
values with table/page cites; Yeager averages computed from its Table 3; Meta and Prolific recomputed on each metric).
Writes data/derived/ch1_literature.csv (+ .meta.json). Status: computed; the per-metric values are not in the thesis.
"""
import os
import shutil
from _common import meta, need, out

src = need(os.path.expanduser('~/Documents/survey-sampling-with-ads/analysis-r/output/literature_comparison.csv'))
name = 'ch1_literature.csv'
shutil.copyfile(src, out(name))
meta(name, __file__, [src], sum(1 for _ in open(src)) - 1, 'literature MADs and ours, on each paper\'s metric')
