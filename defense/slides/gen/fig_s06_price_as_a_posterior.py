"""Slide 6 · Price as a posterior (card f2 · B). RIGHT column only: the model and the formula are Beamer math in
the left column of the frame (see the report / main.tex). Canvas 560 x 450, for a 0.58\\textwidth column
(~0.41 pt per px, the same type scale as the full-width figures).
Data: simulated, not observed. Two strata with true prices $1 and $9, $10 a round for 20 rounds, Poisson arrivals,
Gamma-Poisson posterior with kappa = 0.5, beta = $1 (prior price $2; adopt/budget.py estimate_price defaults).
Values copied from viz-brainstorm/gen/f2.py (seeds 11 and 6, numpy default_rng + scipy gamma.ppf) so this script
runs without scipy: (spent, respondents, posterior mean price, 5% and 95% price quantiles)."""
import math
from house import Fig, T

CHEAP = [(10, 6, 1.6923, .9838, 3.734), (20, 17, 1.2, .8433, 1.8696), (30, 21, 1.4419, 1.0455, 2.1405),
         (40, 38, 1.0649, .8326, 1.419), (50, 47, 1.0737, .8589, 1.3874), (60, 59, 1.0252, .8387, 1.2868),
         (70, 65, 1.084, .8947, 1.3452), (80, 77, 1.0452, .8754, 1.2734), (90, 90, 1.0055, .8529, 1.2062),
         (100, 100, 1.005, .8593, 1.1939), (110, 108, 1.023, .8797, 1.2071), (120, 115, 1.0476, .9048, 1.2296),
         (130, 129, 1.0116, .8806, 1.1763), (140, 139, 1.0108, .8841, 1.1686), (150, 144, 1.045, .9161, 1.205),
         (160, 153, 1.0489, .923, 1.2041), (170, 165, 1.0332, .9134, 1.1799), (180, 180, 1.0028, .891, 1.1385),
         (190, 188, 1.0133, .9025, 1.1472), (200, 203, .9877, .8834, 1.1128)]
EXP = [(10, 1, 7.3333, 2.8152, 62.5273), (20, 2, 8.4, 3.7939, 36.666), (30, 5, 5.6364, 3.1512, 13.5525),
       (40, 6, 6.3077, 3.6669, 13.9175), (50, 6, 7.8462, 4.5613, 17.312), (60, 7, 8.1333, 4.8808, 16.8022),
       (70, 10, 6.7619, 4.3464, 12.2506), (80, 10, 7.7143, 4.9586, 13.976), (90, 12, 7.28, 4.8337, 12.456),
       (100, 12, 8.08, 5.3649, 13.8248), (110, 12, 8.88, 5.896, 15.1936), (120, 14, 8.3448, 5.6865, 13.6659),
       (130, 14, 9.0345, 6.1565, 14.7953), (140, 15, 9.0968, 6.2687, 14.6261), (150, 16, 9.1515, 6.3713, 14.4729),
       (160, 16, 9.7576, 6.7933, 15.4314), (170, 18, 9.2432, 6.5527, 14.2056), (180, 20, 8.8293, 6.3573, 13.2477),
       (190, 21, 8.8837, 6.4414, 13.1885), (200, 21, 9.3488, 6.7787, 13.879)]
PRIOR = 2.0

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
