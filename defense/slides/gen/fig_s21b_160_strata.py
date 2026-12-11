"""Slide 21b · 160 strata: 80 districts x 2 dwelling strata (the Chapter 3 echo of the US 72-cell grid, slide 8).

One square per district, grouped by state, sorted by price within each state (cheap first). The diagonal splits each
square into its two strata: upper-left = solid or semi-solid (70% of the district's sample), lower-right = non-solid
(30%). Square colour = the district's scoping price, cost per completed survey (INR, 23 Jul 2020, one broad ad set per
district: there are no per-stratum prices), on T.chp_ramp as on slide 8. Lower-right triangle in T.tgt where a
lookalike ad set was added for the non-solid stratum (42 of 80).

Data: data/derived/mnm_district_price_mix.csv (cost_per_completion, audienced; derive/mnm_districts.py from ma.csv,
80 districts as run, thesis analyses 79); states from data/derived/mnm_circles.csv. 70/30: mnm-one-shot-make-strata.ipynb.
"""
import math
import house
from house import Fig, T

ST = {r['disthash']: r['state'] for r in house.read_csv('derived/mnm_circles.csv', 'mnm_circles.py')}
D = [dict(h=r['disthash'], c=float(r['cost_per_completion']), aud=r['audienced'] == 'True', s=ST[r['disthash']])
     for r in house.read_csv('derived/mnm_district_price_mix.csv', 'mnm_districts.py')]
assert len(D) == 80
NAUD = sum(d['aud'] for d in D)
LO, HI = math.log(15), math.log(350)
assert LO < math.log(min(d['c'] for d in D)) and math.log(max(d['c'] for d in D)) < HI
t = lambda c: (math.log(c) - LO) / (HI - LO)
col = lambda c: T.ramp_at(T.chp_ramp, t(c))

f = Fig(grid=1.2)
S, G = 34, 5                                   # square, gap


def square(x, y, d=None, size=S, upper=None, lower=None):
    up = upper or col(d['c'])
    lo = lower or (T.tgt if d['aud'] else up)
    f.path(f'M{x},{y} L{x + size},{y} L{x},{y + size} Z', fill=up)
    f.path(f'M{x + size},{y} L{x + size},{y + size} L{x},{y + size} Z', fill=lo)
    f.line(x + size, y, x, y + size, color=T.bg, sw=1.5)


def block(name, x0, y0, cols):
    ds = sorted((d for d in D if d['s'] == name), key=lambda d: d['c'])
    label = 'Chhattisgarh' if name.startswith('Chhat') else name
    f.text(x0, y0 - 12, f'{label} · {len(ds)}', size='tick', weight='emph')
    for i, d in enumerate(ds):
        square(x0 + (i % cols) * (S + G), y0 + (i // cols) * (S + G), d)


f.text(0, 22, '80 districts × 2 dwelling strata = 160 strata', size='label', weight='emph')
block('Uttar Pradesh', 0, 76, 8)
block('Jharkhand', 350, 76, 3)
block('Chhatisgarh', 350, 236, 3)

# ---------------------------------------------------------------- key
KX, KY, KS = 560, 64, 96
square(KX, KY, size=KS, upper=T.chp_ramp[2], lower=T.tgt)
f.text(KX + KS + 18, KY + 22, 'Solid or semi-solid', size='tick', weight='emph')
f.text(KX + KS + 18, KY + 42, '70% of each district', size='floor', color=T.mut)
f.text(KX + KS + 18, KY + KS - 22, 'Non-solid', size='tick', weight='emph', color=T.tgt)
f.text(KX + KS + 18, KY + KS - 2, '30% of each district', size='floor', color=T.mut)
f.text(KX, KY + KS + 34, f'Lookalike ads for the non-solid stratum', size='tick', color=T.tgt, weight='emph')
f.text(KX, KY + KS + 54, f'added in {NAUD} of 80 districts', size='tick', color=T.tgt)

# price legend
ly, lx, lw = 290, KX, 300
f.text(lx, ly - 14, 'Price per completed survey, by district', size='tick', color=T.mut)
for i in range(52):
    f.rect(lx + i * lw / 52, ly, lw / 52 + .6, 16, fill=T.ramp_at(T.chp_ramp, i / 51))
for v in (20, 50, 100, 300):
    f.text(lx + lw * t(v), ly + 40, f'₹{v}', size='tick', color=T.mut, anchor='mid')

f.text(0, 452, 'Sorted by price within each state · price: scoping survey, Jul 2020, one per district '
       '(no per-stratum prices) · 80 districts as run (thesis analyses 79)', size='floor', color=T.mut)
f.save('s21b-160-strata')
