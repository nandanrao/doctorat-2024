"""Slide 42 · Sanity check: the raw data (card b3 · B3-A4 "one row, one axis: % of possible range", redrawn in
the B3-F arrow form so the eight labels stay readable). Two overlay steps:
  -a  control only: baseline -> endline group mean, as % of each outcome's possible range (100 = the ceiling)
  -b  + the encouraged arm
Data: defense/data/bebbo/pre_post_means.csv (Python port of bebbo/code/pre_post.R; matches thesis Figs E5-E7),
endline respondents, pooled Serbia + Bulgaria. "Encouraged" = the two treated take-up groups of that file
(treated-low-takeup + treated-high-takeup) pooled, i.e. their n-weighted mean per wave: the randomized arm.
The thesis figures show the two take-up groups separately; the 29 high-take-up users are cut here (see notes).
Colour: control = grey, encouraged = ink (the deck's treated = ink / control = grey rule); no SES/platform hue."""
import csv, os
from house import Fig, T, HAIR

HERE = os.path.dirname(os.path.abspath(__file__))
M = {(r['outcome'], r['group'], int(r['wave'])): r
     for r in csv.DictReader(open(os.path.join(HERE, '..', '..', 'data', 'bebbo', 'pre_post_means.csv')))}
OUT = ['health_knw', 'dev_knw_recog', 'confidence', 'attitude',
       'was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility']
LAB = {'health_knw': 'Vaccine knowledge', 'dev_knw_recog': 'Child dev. knowledge',
       'confidence': 'Parenting confidence', 'attitude': 'Attitude to phys. punishment',
       'was_breastfed': 'Breastfed', 'practices_24': 'Activities, past 24h',
       'practices_agree': 'Positive practices', 'practices_hostility': 'Hostile practices'}


def pomp(o, v):
    r = M[(o, 'control', 0)]
    lo, hi = float(r['scale_min']), float(r['scale_max'])
    return 100 * (v - lo) / (hi - lo)


def mean(o, groups, w):
    rs = [M[(o, g, w)] for g in groups]
    n = sum(float(r['n']) for r in rs)
    return pomp(o, sum(float(r['n']) * float(r['mean_raw']) for r in rs) / n)


ARMS = [('Control', ['control'], T.neu), ('Encouraged', ['treated-low-takeup', 'treated-high-takeup'], T.ink)]
LX = 372
X0, X1, LO, HI = 392, 900, 30, 100
X = Fig.scale(LO, HI, X0, X1)
top, rh = 56, 42


def arrow(f, xa, xb, y, c):
    f.circle(xa, y, 5, fill=c)
    if abs(xb - xa) > 14:
        f.arrow(xa, y, xb, y, color=c, sw=3.5, head=13)
    else:                                            # change too small for an arrowhead: dot + bar
        f.line(xa, y, xb, y, color=c, sw=3.5)
        f.line(xb, y - 7, xb, y + 7, color=c, sw=3.5)


def build(step):
    f = Fig(grid=1.2)
    ybot = top + rh * len(OUT) - rh / 2 + 6
    for v in (40, 60, 80):
        f.line(X(v), top - 18, X(v), ybot, color=T.rule, sw=HAIR)
        f.text(X(v), ybot + 26, f'{v}%', size='tick', color=T.mut, anchor='mid')
    f.rect(X(100), top - 18, 10, ybot - top + 18, fill=T.ink)       # the ceiling wall
    f.text(X(100) + 5, top - 30, 'ceiling', size='tick', weight='emph', anchor='mid')
    f.text(X(100) + 5, ybot + 26, '100%', size='tick', weight='emph', anchor='mid')
    f.text((X0 + X1) / 2, ybot + 54, 'group mean, % of the possible range of the score', size='tick', color=T.mut, anchor='mid')
    # legend as direct labels on the top row
    arms = ARMS[:1] if step == 'a' else ARMS
    for k, (name, _, c) in enumerate(arms):
        f.text(X0 + k * 170, top - 30, name, size='label', weight='emph', color=c)
    for i, o in enumerate(OUT):
        y = top + i * rh
        f.text(LX, y + 9, LAB[o], size='label', anchor='end')
        for k, (name, gs, c) in enumerate(arms):
            yy = y + (0 if step == 'a' else (-7 if k == 0 else 7))
            arrow(f, X(mean(o, gs, 0)), X(mean(o, gs, 1)), yy, c)
    f.save(f's42-sanity-check-the-raw-data-{step}')


for s in ('a', 'b'):
    build(s)
