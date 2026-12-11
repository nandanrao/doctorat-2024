"""Slide 21b · 160 strata: 80 districts x 2 dwelling strata (the Chapter 3 echo of the US 72-cell grid, slide 8).

One square per district, grouped by state, sorted within each state by the broad ad set's price. The diagonal splits
each square into its two strata, each recruited by its own ad set: upper-left = solid or semi-solid (broad ad set,
70% of the district's sample), lower-right = non-solid (lookalike ad set, 30%). Each triangle is coloured by its own
ad set's price, INR per Messenger conversation started (Meta Insights, January 2021 cross-section round, lifetime from
7 Jan 2021), on T.chp_ramp (log) as on slide 8. Per conversation, not per completed respondent: respondents carry no
ad-set attribution. At baseline (Jul-Aug 2020) only 42 districts had a lookalike ad set; in Jan 2021 all 80 did.

Data: data/derived/mnm_adset_costs.csv (derive/mnm_adsets.py, from vlab-research/campaigns/meta-analysis-data/
mnm-jan-2021); states from data/derived/mnm_circles.csv. 70/30: mnm-one-shot-make-strata.ipynb.
"""
import math
import house
from house import Fig, T

ST = {r['disthash']: r['state'] for r in house.read_csv('derived/mnm_circles.csv', 'mnm_circles.py')}
P = {}
for r in house.read_csv('derived/mnm_adset_costs.csv', 'mnm_adsets.py'):
    P.setdefault(r['disthash'], {})[r['adset']] = float(r['inr_per_conversation'])
D = [dict(h=h, b=v['broad'], l=v['lookalike'], s=ST[h]) for h, v in P.items()]
assert len(D) == 80
med = lambda xs: sorted(xs)[len(xs) // 2 - 1: len(xs) // 2 + 1]
MB, ML = (sum(med([d[k] for d in D])) / 2 for k in 'bl')
LO, HI = math.log(6), math.log(650)
assert all(LO < math.log(d[k]) < HI for d in D for k in 'bl')
t = lambda c: (math.log(c) - LO) / (HI - LO)
col = lambda c: T.ramp_at(T.chp_ramp, t(c))

f = Fig(grid=1.2)
S, G = 34, 5                                   # square, gap


def square(x, y, d=None, size=S, upper=None, lower=None):
    up = upper or col(d['b'])
    lo = lower or col(d['l'])
    f.path(f'M{x},{y} L{x + size},{y} L{x},{y + size} Z', fill=up)
    f.path(f'M{x + size},{y} L{x + size},{y + size} L{x},{y + size} Z', fill=lo)
    f.line(x + size, y, x, y + size, color=T.bg, sw=1.5)


def block(name, x0, y0, cols):
    ds = sorted((d for d in D if d['s'] == name), key=lambda d: d['b'])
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
square(KX, KY, size=KS, upper=T.chp_ramp[2], lower=T.chp_ramp[1])
f.line(KX + KS, KY, KX, KY + KS, color=T.ink, sw=1.5)
f.text(KX + KS + 18, KY + 22, 'Solid or semi-solid', size='tick', weight='emph')
f.text(KX + KS + 18, KY + 42, '70% · broad ads', size='floor', color=T.mut)
f.text(KX + KS + 18, KY + KS - 22, 'Non-solid', size='tick', weight='emph', color=T.tgt)
f.text(KX + KS + 18, KY + KS - 2, '30% · lookalike ads', size='floor', color=T.mut)
f.text(KX, KY + KS + 40, 'Median price per conversation', size='tick', color=T.mut)
f.text(KX, KY + KS + 68, f'broad ₹{MB:.0f}', size='label', weight='emph')
f.text(KX + 150, KY + KS + 68, f'lookalike ₹{ML:.0f}', size='label', weight='emph', color=T.tgt)

# price legend
ly, lx, lw = 316, KX, 340
f.text(lx, ly - 14, 'Price per conversation started, each ad set', size='tick', color=T.mut)
for i in range(52):
    f.rect(lx + i * lw / 52, ly, lw / 52 + .6, 16, fill=T.ramp_at(T.chp_ramp, i / 51))
for v in (10, 30, 100, 300):
    f.text(lx + lw * t(v), ly + 40, f'₹{v}', size='tick', color=T.mut, anchor='mid')

f.text(0, 452, 'Sorted by the broad price within each state · Meta-reported prices, January 2021 recruitment round, '
       'per Messenger conversation started · 80 districts as run (thesis analyses 79)', size='floor', color=T.mut)
f.save('s21b-160-strata')
