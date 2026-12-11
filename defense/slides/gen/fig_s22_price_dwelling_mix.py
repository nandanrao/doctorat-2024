"""Slide 22 · Price and dwelling mix per district (card m9 · D1 · price ladder with the dwelling mix underneath).

Districts sorted by price, one column each. Top: cost per completed scoping survey (log; one price per district:
there are no per-stratum prices). Bottom: the same district's non-solid share in scoping against the 30% quota;
dark slate = a lookalike ad set was added there. Colour: price = the platform's side (T.chp); non-solid = the
low-SES side (T.tgt ramp).

Data: ~/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv (80 districts as run; the thesis analyses 79),
columns cost_per_completion (INR, Aug 2020 scoping), kutchas (non-solid share), audienced (lookalike added; agrees
with cities.csv include_audience for 80/80). Quota 30%: mnm-one-shot-make-strata.ipynb. Same data as
viz-brainstorm/gen/m9brain.py ladder().
"""
import csv, math, os
from house import Fig, T

MA = os.path.expanduser('~/Documents/malaria-no-more/analysis/analysis/data/raw/ma.csv')
D = [dict(k=float(r['kutchas']), c=float(r['cost_per_completion']), aud=r['audienced'] == 'True')
     for r in csv.DictReader(open(MA))]
assert len(D) == 80
D.sort(key=lambda d: d['c'])
Q = 0.30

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

# ---------------------------------------------------------------- bottom: non-solid share
BY0, BY1 = 262, 400                      # 0..50%
by = lambda s: BY1 - s / 0.5 * (BY1 - BY0)
for i, d in enumerate(D):
    x = X0 + i * cw
    f.rect(x + .8, by(d['k']), cw - 1.6, BY1 - by(d['k']), fill=T.tgt_dark if d['aud'] else T.tgt_ramp[2])
f.line(X0, BY1, X1, BY1, color=T.ink, sw=1.5)
f.text(X0 - 10, BY1 + 8, '0%', size='tick', color=T.mut, anchor='end')
f.line(X0, by(Q), X1, by(Q), color=T.ink, sw=2, dash='7 5')
f.text(X0 - 10, by(Q) + 8, '30%', size='tick', color=T.ink, anchor='end', weight='emph')
f.text(X0, 244, 'Non-solid share in scoping, vs the 30% quota', size='tick', color=T.tgt, weight='emph')
f.rect(640, 228, 18, 18, fill=T.tgt_dark)
f.text(666, 245, 'lookalike ad set added', size='tick', color=T.tgt_dark, weight='emph')

f.text(X0, 440, '← cheaper', size='tick', color=T.mut)
f.text(X1, 440, 'dearer →', size='tick', color=T.mut, anchor='end')
f.text((X0 + X1) / 2, 440, '80 districts as run (thesis analyses 79), Aug 2020', size='floor', color=T.mut, anchor='mid')
f.save('s22-price-and-dwelling-mix-per-district')
