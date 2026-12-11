"""Slide 36 · Cost-effectiveness vs malaria interventions (card m10 · D3).
Data: data/thesis/cost_effectiveness.yaml. Ours: thesis ch2 body.tex §Cost-effectiveness: US$202,000 ad spend / 30,888-60,390 recorded cases averted (extrapolated
to 22 states) = $3.40-6.50 per recorded case; true incidence ~22x recorded (World Malaria Report) -> $0.15-0.30.
Benchmarks quoted exactly as in viz-brainstorm/gen/m10b.py from Conteh et al. (2021, Value in Health), cost per
case/episode averted, 2018 USD: ITN vs none $5.85 (1 study); larviciding, Tanzania, societal $2.62; IPTi $0.86-22.46
(2 studies); SMC, Ghana, median $121.5. Same log ruler ($0.1-$1,000) as slide 37.
Ours, true cases (the headline, lowest estimate) = T.chp (the deck's alert colour) on a T.band row highlight;
ours, recorded cases = chp_ramp[2]; benchmarks = grey."""
import math
import house
from house import Fig, T, HAIR

f = Fig(grid=1.2)
LX, A, B, LO, HI = 344, 366, 870, 0.1, 1000
X = lambda v: A + (B - A) * (math.log10(v) - math.log10(LO)) / (math.log10(HI) - math.log10(LO))
CE = house.load_yaml('thesis/cost_effectiveness.yaml')
O = CE['ours']
ROWS = [('Ours, recorded cases', 'clinic records', O['per_recorded_case']['lo'], O['per_recorded_case']['hi'], True),
        ('Ours, true cases', f"recorded × {O['underreporting_factor']['value']} under-reporting",
         O['per_true_case']['lo'], O['per_true_case']['hi'], True)] + [None] + \
    [(r['name'], r['sub'], r['lo'], r['hi'], False) for r in CE['malaria_interventions']['rows']]
money = lambda v: f'${v:.2f}' if v < 10 and v not in (1,) else f'${v:g}'
y, top = 40, 22
ys = []
for r in ROWS:
    if r is None:
        f.line(20, y - 16, 940, y - 16, color=T.rule, sw=HAIR); y += 16; continue
    ys.append((r, y)); y += 57
ybot = y - 57 + 32
for t in (0.1, 1, 10, 100, 1000):
    f.line(X(t), top, X(t), ybot, color=T.rule, sw=HAIR)
    f.text(X(t), ybot + 24, f'${t:,g}', size='tick', color=T.mut, anchor='mid')
f.text(B, ybot + 24 + 26, 'per case averted, log scale', size='floor', color=T.mut, anchor='end')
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
    v = money(lo) if hi == lo else f'{money(lo)}–{hi:.2f}'.replace('.00', '')
    f.text(X(hi) + 16, yy + 2, v, size='label' if ours else 'tick', weight='bold' if key else 'emph' if ours else 'normal',
           color=T.chp if key else T.ink if ours else T.mut)
f.text(20, 452, 'Benchmarks: Conteh et al. (2021), Value in Health; 2018 USD. Ours: ad spend only ($202k), 22 states.',
       size='floor', color=T.mut)
f.save('s36-cost-effectiveness-vs-malaria-interventi')
