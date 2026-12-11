"""Slide 22b · Price vs malaria, per district (scatter companion to slide 22's price ladder).

One dot per district (80 as run): x = cost per completed scoping survey (INR, log), y = share of scoping respondents
reporting household malaria in the last 5 years. Line: OLS of the share on log price. Right: Pearson r (log price),
and the mean share in the cheapest and dearest quarter of districts by price.
All statistics here are derived from data/derived/mnm_district_price_mix.csv (not in the thesis): see the notes.
"""
import math
import house
from house import Fig, T

D = [(float(r['cost_per_completion']), float(r['malaria']))
     for r in house.read_csv('derived/mnm_district_price_mix.csv', 'mnm_districts.py')]
assert len(D) == 80
n = len(D)
lx = [math.log(c) for c, _ in D]
ys = [m for _, m in D]
mx, my = sum(lx) / n, sum(ys) / n
sxy = sum((a - mx) * (b - my) for a, b in zip(lx, ys))
sxx = sum((a - mx) ** 2 for a in lx)
syy = sum((b - my) ** 2 for b in ys)
r = sxy / math.sqrt(sxx * syy)
b1 = sxy / sxx
b0 = my - b1 * mx
cs = sorted(c for c, _ in D)
q1, q3 = cs[n // 4 - 1], cs[3 * n // 4]
lo_q = [m for c, m in D if c <= q1]
hi_q = [m for c, m in D if c >= q3]
m_lo, m_hi = sum(lo_q) / len(lo_q), sum(hi_q) / len(hi_q)

f = Fig(grid=1.2)
X0, X1, Y0, Y1 = 110, 640, 40, 380
LO, HI = math.log(15), math.log(400)
assert LO < min(lx) and max(lx) < HI and max(ys) < 0.6
px = lambda c: X0 + (math.log(c) - LO) / (HI - LO) * (X1 - X0)
py = Fig.scale(0, 0.6, Y1, Y0)

for v in (0, 0.2, 0.4, 0.6):
    f.line(X0, py(v), X1, py(v), color=T.ink if v == 0 else T.rule, sw=1.5 if v == 0 else 1)
    f.text(X0 - 12, py(v) + 6, f'{v:.0%}', size='tick', color=T.mut, anchor='end')
for c in (20, 50, 100, 300):
    f.text(px(c), Y1 + 28, f'₹{c}', size='tick', color=T.mut, anchor='mid')
f.text((X0 + X1) / 2, Y1 + 58, 'Cost per completed survey (log)', size='tick', color=T.chp, weight='emph', anchor='mid')
f.text(X0 - 12, Y0 - 18, 'Households with malaria in the last 5 years', size='tick', color=T.tgt, weight='emph')

for c, m in D:
    f.circle(px(c), py(m), 5.5, fill=T.tgt, stroke=T.bg, sw=1)
a, b = math.exp(LO + 0.03), math.exp(HI - 0.03)
f.line(px(a), py(b0 + b1 * math.log(a)), px(b), py(b0 + b1 * math.log(b)), color=T.ink, sw=2)

# ---------------------------------------------------------------- right: the numbers
RX = 710
f.text(RX, 90, f'r = {r:.2f}', size='big', weight='bold')
f.text(RX, 124, 'dearer districts report', size='tick', color=T.mut)
f.text(RX, 146, 'more malaria', size='tick', color=T.mut)
f.line(RX, 186, 930, 186, color=T.rule, sw=1)
f.text(RX, 224, 'Cheapest quarter of districts', size='tick', color=T.mut)
f.text(RX, 262, f'{m_lo:.0%}', size='head', weight='bold', color=T.tgt)
f.text(RX, 314, 'Dearest quarter of districts', size='tick', color=T.mut)
f.text(RX, 352, f'{m_hi:.0%}', size='head', weight='bold', color=T.tgt)

f.text(0, 460, f'Scoping survey, Jul–Aug 2020 · one dot per district, {n} districts as run (thesis analyses 79) · '
       'line: least squares on log price', size='floor', color=T.mut)
f.save('s22b-price-vs-malaria')
