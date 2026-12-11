"""Slide 6 · Price as a posterior (card f2 · B). RIGHT column only: the model and the formula are Beamer math in
the left column of the frame (see the report / main.tex). Canvas 560 x 450, for a 0.58\\textwidth column
(~0.41 pt per px, the same type scale as the full-width figures).
Data: simulated, not observed. Two strata with true prices $1 and $9, $10 a round for 20 rounds, Poisson arrivals,
Gamma-Poisson posterior with kappa = 0.5, beta = $1 (prior price $2; adopt/budget.py estimate_price defaults).
Values (data/thesis/price_posterior_sim.yaml, status simulated) copied from viz-brainstorm/gen/f2.py (seeds 11 and 6, numpy default_rng + scipy gamma.ppf) so this script
runs without scipy: (spent, respondents, posterior mean price, 5% and 95% price quantiles)."""
import math
import house
from house import Fig, T

SIM = house.load_yaml('thesis/price_posterior_sim.yaml')
K = ('spent', 'respondents', 'price_mean', 'price_q05', 'price_q95')
CHEAP = [tuple(r[k] for k in K) for r in SIM['strata']['cheap']['rounds']]
EXP = [tuple(r[k] for k in K) for r in SIM['strata']['expensive']['rounds']]
PRIOR = SIM['prior_price']

f = Fig(w=672, h=540, grid=1.2)
x0, x1, y0, y1 = 62, 522, 40, 380
lo, hi = math.log(0.55), math.log(30)
X = Fig.scale(0, 200, x0, x1)


def Y(v):
    return y1 - (math.log(min(max(v, .55), 30)) - lo) / (hi - lo) * (y1 - y0)


f.text(0, 20, 'estimated price per respondent · 90% band', size='tick', color=T.mut)
for v in (1, 3, 9, 27):
    f.line(x0, Y(v), x1, Y(v), color=T.rule, sw=1.5)
    f.text(x0 - 10, Y(v) + 8, f'${v}', size='tick', color=T.mut, anchor='end')
f.line(x0, y1, x1, y1, color=T.mut, sw=1.5)
for b in (0, 100, 200):
    f.text(X(b), y1 + 28, f'${b}', size='tick', color=T.mut, anchor='mid')
f.text((x0 + x1) / 2, y1 + 58, 'spent in the stratum so far', size='tick', color=T.mut, anchor='mid')

for pth, true, line, band, lab, dy in ((EXP, 9, T.chp_dark, T.chp_ramp[1], '$9 stratum', -14),
                                       (CHEAP, 1, T.chp_ramp[3], T.chp_ramp[0], '$1 stratum', 30)):
    pts = [(X(b), Y(h)) for b, n, p, l, h in pth] + [(X(b), Y(l)) for b, n, p, l, h in reversed(pth)]
    f.path('M' + ' L'.join(f'{a:.1f},{c:.1f}' for a, c in pts) + ' Z', fill=band, stroke=None)
    f.line(x0, Y(true), x1, Y(true), color=T.mut, sw=1.5, dash='6 5')
    f.polyline([(X(0), Y(PRIOR))] + [(X(b), Y(p)) for b, n, p, l, h in pth], color=line, sw=3.5)
    f.text(x1, Y(true) + dy, lab, size='label', weight='emph', color=line, anchor='end')
f.circle(X(0), Y(PRIOR), 7, fill=T.ink)
f.text(X(0) + 14, Y(PRIOR) - 12, 'prior $2', size='tick')
f.text(x1, y1 + 58, 'simulated', size='floor', color=T.mut, anchor='end', italic=True)
f.save('s06-price-as-a-posterior')
