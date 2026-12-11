"""Phase 5 test: a chart and its table read the same YAML, so changing one number changes both.

Copies defense/data to a temp dir, changes the bednet High-SES estimate in thesis/survey_outcomes.yaml
(0.067 -> 0.071), renders fig_s26 and the tables against the copy (DEFENSE_DATA), checks both outputs show the new
number and not the old one, then rebuilds both from the real data. The real data is never written.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.dirname(HERE)
DATA = os.path.join(os.path.dirname(SLIDES), 'data')
PY = sys.executable


def run(env=None):
    e = dict(os.environ, **(env or {}))
    for s in ('fig_s26_survey_outcomes.py', 'tables.py'):
        subprocess.run([PY, s], cwd=os.path.join(SLIDES, 'gen'), env=e, check=True, capture_output=True)
    svg = open(os.path.join(SLIDES, 'figs', 's26-survey-outcomes.svg'), encoding='utf-8').read()
    tbl = open(os.path.join(SLIDES, 'build', 'tables', 'survey_outcomes.html'), encoding='utf-8').read()
    return svg, tbl


tmp = tempfile.mkdtemp()
try:
    shutil.copytree(os.path.join(DATA, 'thesis'), os.path.join(tmp, 'thesis'))
    p = os.path.join(tmp, 'thesis', 'survey_outcomes.yaml')
    y = open(p).read()
    old = "high:  {b: 0.067, se: 0.024"
    assert old in y, 'test anchor not found in survey_outcomes.yaml'
    open(p, 'w').write(y.replace(old, "high:  {b: 0.071, se: 0.024"))
    svg, tbl = run({'DEFENSE_DATA': tmp})
    ok = ('+7.1***' in svg and '+6.7***' not in svg and '0.071' in tbl and '0.067' not in tbl)
finally:
    shutil.rmtree(tmp)
    run()            # restore outputs from the real data
print('single-source test:', 'ok (chart and table both changed)' if ok else 'FAILED')
sys.exit(0 if ok else 1)
