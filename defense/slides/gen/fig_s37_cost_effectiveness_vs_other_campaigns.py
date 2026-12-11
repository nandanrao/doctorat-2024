"""Slide 37 · Cost-effectiveness vs other campaigns (card m10 · G3). Outcomes differ: orders of magnitude only.
Data: data/thesis/cost_effectiveness.yaml. Ours: thesis ch2 body.tex §Cost-effectiveness, $3.40-6.50 per recorded malaria case averted (ad spend only);
true incidence ~22x recorded (World Malaria Report) -> $0.15-0.30, as on slide 36.
Comparators quoted exactly as in viz-brainstorm/gen/m10b.py, as summarized in Athey et al. (2023, PNAS), p. 2, cost per
extra COVID/flu vaccination: YouTube ads $1 (Larsen et al.); Meta ads $5.68 (Athey et al.: $3.41 per influenced person x
survey-to-vaccination bridge); Vax-a-Million lottery, Ohio $49-68 (2 studies); flu outreach to US seniors $88-380
(Krieger et al.); cash for COVID vaccination, Sweden $400 (Campos-Mercade et al.). Same log ruler as slide 36.
Ours, true cases (the headline, lowest estimate) = T.chp (the deck's alert colour) on a T.band row highlight;
ours, recorded cases = chp_ramp[2]; comparators = grey."""
import math
import house
from house import Fig, T, HAIR

f = Fig(grid=1.2)
LX, A, B, LO, HI = 344, 366, 870, 0.1, 1000
X = lambda v: A + (B - A) * (math.log10(v) - math.log10(LO)) / (math.log10(HI) - math.log10(LO))
CE = house.load_yaml('thesis/cost_effectiveness.yaml')
O = CE['ours']
ROWS = [('Ours, recorded cases', 'per recorded malaria case averted', O['per_recorded_case']['lo'], O['per_recorded_case']['hi'], True),
        ('Ours, true cases', f"recorded × {O['underreporting_factor']['value']} under-reporting",
         O['per_true_case']['lo'], O['per_true_case']['hi'], True)] + [None] + \
    [(r['name'], r['sub'], r['lo'], r['hi'], False) for r in CE['campaigns']['rows']]
money = lambda v: f'${v:.2f}' if v < 10 and v != int(v) else f'${v:g}'
y, top = 40, 22
ys = []
for r in ROWS:
    if r is None:
        f.line(20, y - 16, 940, y - 16, color=T.rule, sw=HAIR); y += 16; continue
    ys.append((r, y)); y += 48
ybot = y - 48 + 32
for t in (0.1, 1, 10, 100, 1000):
    f.line(X(t), top, X(t), ybot, color=T.rule, sw=HAIR)
    f.text(X(t), ybot + 24, f'${t:,g}', size='tick', color=T.mut, anchor='mid')
f.text(B, ybot + 24 + 26, 'per extra outcome, log scale', size='floor', color=T.mut, anchor='end')
for (lab, sub, lo, hi, ours), yy in ys:
    key = ours and 'true' in lab
    if key:
        f.rect(LX + 14, yy - 28, 940 - LX - 14, 40, fill=T.band, rx=6)
for (lab, sub, lo, hi, ours), yy in ys:
    key = ours and 'true' in lab
    c = T.chp if key else T.chp_ramp[2] if ours else T.neu
    f.text(LX, yy + 2, lab, size='label', weight='emph' if ours else 'normal', anchor='end',
           color=T.chp if key else None)
    f.text(LX, yy + 26, sub, size='floor', color=T.mut, anchor='end')
    if hi > lo:
        f.line(X(lo), yy - 6, X(hi), yy - 6, color=c, sw=14, cap='round')
    else:
        f.circle(X(lo), yy - 6, 9, fill=c)
    v = money(lo) if hi == lo else f'{money(lo)}–{hi:.2f}'.replace('.00', '') if ours else f'{money(lo)}–{hi:g}'
    f.text(X(hi) + 16, yy + 2, v, size='label' if ours else 'tick', weight='bold' if key else 'emph' if ours else 'normal',
           color=T.chp if key else T.ink if ours else T.mut)
f.text(20, 452, 'Comparators: per extra vaccination, as summarized in Athey et al. (2023), PNAS, p. 2.',
       size='floor', color=T.mut)
f.save('s37-cost-effectiveness-vs-other-campaigns')
