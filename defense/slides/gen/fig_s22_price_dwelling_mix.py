"""Slide 22 · Price and malaria per district (price ladder with each district's malaria share underneath).

Districts sorted by price, one column each. Top: cost per completed scoping survey (log; one price per district:
there are no per-stratum prices). Bottom: the same district's share of scoping
respondents reporting household malaria in the last 5 years (ma.csv `malaria`; mean 0.186 over the 80, thesis
Table districts_balance 0.190 / 0.184 treated / control over 79). Colour: price = the platform's side (T.chp);
malaria = the target side (T.tgt).

Data: data/derived/mnm_district_price_mix.csv (derive/mnm_districts.py, from malaria-no-more raw/ma.csv; 80 districts as run; the thesis analyses 79),
columns cost_per_completion (INR, Aug 2020 scoping), kutchas (non-solid share), audienced (lookalike added; agrees
with cities.csv include_audience for 80/80). Quota 30%: mnm-one-shot-make-strata.ipynb. Same data as
viz-brainstorm/gen/m9brain.py ladder().
"""
import math
import house
from house import Fig, T

D = [dict(k=float(r['kutchas']), c=float(r['cost_per_completion']), aud=r['audienced'] == 'True', m=float(r['malaria']))
     for r in house.read_csv('derived/mnm_district_price_mix.csv', 'mnm_districts.py')]
assert len(D) == 80
D.sort(key=lambda d: d['c'])

f = Fig(grid=1.2)
X0, X1 = 150, 945
cw = (X1 - X0) / len(D)
LO, HI = math.log(10), math.log(400)
assert LO < math.log(min(d['c'] for d in D)) and math.log(max(d['c'] for d in D)) < HI

# ---------------------------------------------------------------- top: price (log)
PY0, PY1 = 40, 210
py = lambda c: PY1 - (math.log(c) - LO) / (HI - LO) * (PY1 - PY0)
for c in (20, 50, 100, 300):
    f.line(X0, py(c), X1, py(c), color=T.rule, sw=1.5)
    f.text(X0 - 10, py(c) + 8, f'₹{c}', size='tick', color=T.mut, anchor='end')
for i, d in enumerate(D):
    x = X0 + i * cw
    f.rect(x + .8, py(d['c']), cw - 1.6, PY1 - py(d['c']), fill=T.chp)
f.text(X0, 22, 'Cost per completed survey, one per district (log)', size='tick', color=T.chp, weight='emph')

# ---------------------------------------------------------------- bottom: malaria, scoping survey
BY0, BY1 = 262, 400                      # 0..60%
TOP = 0.6
assert max(d['m'] for d in D) < TOP
by = lambda s: BY1 - s / TOP * (BY1 - BY0)
for v in (0.2, 0.4):
    f.line(X0, by(v), X1, by(v), color=T.rule, sw=1.5)
    f.text(X0 - 10, by(v) + 8, f'{v:.0%}', size='tick', color=T.mut, anchor='end')
for i, d in enumerate(D):
    x = X0 + i * cw
    f.rect(x + .8, by(d['m']), cw - 1.6, BY1 - by(d['m']), fill=T.tgt)
f.line(X0, BY1, X1, BY1, color=T.ink, sw=1.5)
f.text(X0 - 10, BY1 + 8, '0%', size='tick', color=T.mut, anchor='end')
f.text(X0, 244, 'Households with malaria in the last 5 years, same district', size='tick', color=T.tgt, weight='emph')

f.text(X0, 440, '← cheaper', size='tick', color=T.mut)
f.text(X1, 440, 'dearer →', size='tick', color=T.mut, anchor='end')
f.text((X0 + X1) / 2, 440, 'Scoping survey, Jul–Aug 2020 · 80 districts as run (thesis analyses 79)', size='floor', color=T.mut, anchor='mid')
f.save('s22-price-and-dwelling-mix-per-district')
