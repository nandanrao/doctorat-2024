"""Slide 9 · How close did we get? (card f4 · E · actual vs optimal, 72 cells).
Data: ~/Documents/survey-sampling-with-ads/us-production/data/derived/optimum_vs_actual.csv (optimum_vs_actual.py),
rows with price_incl_incentive = True (ad cost + $5 incentive, as the optimizer priced it). Optimum = cost-aware
closed form n* proportional to W / sqrt(p) (equal sigma), same total. Key numbers are recomputed here:
cells within +-25% of the optimum, and the variance (sum W^2 / n) of the actual and of the price-blind
(proportional) allocation relative to the optimum's. Dot shade = the cell's price (T.chp_ramp, as on slide 8)."""
import csv, math, os
from house import Fig, T

D = os.path.expanduser('~/Documents/survey-sampling-with-ads/us-production/data/derived/optimum_vs_actual.csv')
R = [r for r in csv.DictReader(open(D)) if r['price_incl_incentive'] == 'True']
W = [float(r['W']) for r in R]


def V(k):
    return sum(w * w / float(r[k]) for w, r in zip(W, R))


within = sum(abs(float(r['actual_over_optimum']) - 1) <= .25 for r in R)
v_act = 100 * (V('n_actual') / V('n_optimum') - 1)
v_prop = 100 * (V('n_proportional') / V('n_optimum') - 1)

f = Fig(grid=1.2)
L, Rr, Tt, B = 96, 500, 12, 392            # square plot, log-log
lo, hi = math.log(5), math.log(60)
X = lambda v: L + (Rr - L) * (math.log(v) - lo) / (hi - lo)
Y = lambda v: B - (B - Tt) * (math.log(v) - lo) / (hi - lo)
# +-25% band and the diagonal
f.path(f'M{X(5):.1f},{Y(5 * 1.25):.1f} L{X(60 / 1.25):.1f},{Y(60):.1f} L{X(60):.1f},{Y(60):.1f} '
       f'L{X(60):.1f},{Y(60 * .75):.1f} L{X(5 / .75):.1f},{Y(5):.1f} L{X(5):.1f},{Y(5):.1f} Z', fill=T.neu_tint)
for v in (5, 10, 20, 40):
    f.line(X(v), Tt, X(v), B, color=T.rule, sw=1.5).line(L, Y(v), Rr, Y(v), color=T.rule, sw=1.5)
    f.text(X(v), B + 28, str(v), size='tick', color=T.mut, anchor='mid')
    f.text(L - 10, Y(v) + 8, str(v), size='tick', color=T.mut, anchor='end')
f.line(X(5), Y(5), X(60), Y(60), color=T.ink, sw=1.5, dash='6 5')
pr = [float(r['price']) for r in R]; pl, ph = math.log(min(pr)), math.log(max(pr))
for r in sorted(R, key=lambda r: float(r['price'])):
    u = (math.log(float(r['price'])) - pl) / (ph - pl)
    f.circle(X(float(r['n_optimum'])), Y(int(r['n_actual'])), 7, fill=T.ramp_at(T.chp_ramp, .25 + .75 * u),
             stroke=T.bg, sw=1.5)
f.text(X(49), Y(54) + 8, 'actual = optimal', size='tick', color=T.mut, anchor='end')
f.text(X(6.6), Y(5.6), '±25%', size='tick', color=T.mut)
f.text((L + Rr) / 2, B + 58, 'optimal respondents, given the cell’s price', size='tick', color=T.mut, anchor='mid')
f.text(22, (Tt + B) / 2, 'actual respondents', size='tick', color=T.mut, anchor='mid',
       extra=f'transform="rotate(-90 22 {(Tt + B) / 2})"')
# the result, right
rx = 560
f.text(rx, 70, f'{within} of {len(R)} cells', size='big', weight='bold')
f.text(rx, 104, 'within ±25% of the optimum', size='label')
f.text(rx, 190, f'Variance {v_act:.1f}% above', size='label', weight='emph')
f.text(rx, 222, 'the optimum’s', size='label')
f.text(rx, 290, f'Ignoring price: {v_prop:.1f}% above', size='label', color=T.mut)
f.text(rx, 386, 'darker dot = pricier cell', size='tick', color=T.mut)
f.save('s09-how-close-did-we-get')
print(within, round(v_act, 2), round(v_prop, 2))
