"""Slide 37 · Cost-effectiveness vs other campaigns (card m10 · G3). Outcomes differ: orders of magnitude only.
Ours: thesis ch2 body.tex §Cost-effectiveness, $3.40-6.50 per recorded malaria case averted (ad spend only).
Comparators quoted exactly as in viz-brainstorm/gen/m10b.py, as summarized in Athey et al. (2023, PNAS), p. 2, cost per
extra COVID/flu vaccination: YouTube ads $1 (Larsen et al.); Meta ads $5.68 (Athey et al.: $3.41 per influenced person x
survey-to-vaccination bridge); Vax-a-Million lottery, Ohio $49-68 (2 studies); flu outreach to US seniors $88-380
(Krieger et al.); cash for COVID vaccination, Sweden $400 (Campos-Mercade et al.). Same log ruler as slide 36.
Ours = ink, comparators = grey."""
import math
from house import Fig, T, HAIR

f = Fig(grid=1.2)
LX, A, B, LO, HI = 344, 366, 870, 0.1, 1000
X = lambda v: A + (B - A) * (math.log10(v) - math.log10(LO)) / (math.log10(HI) - math.log10(LO))
ROWS = [('Ours: malaria ads', 'per recorded case averted', 3.4, 6.5, True),
        None,
        ('YouTube ads', 'COVID vaccine', 1, 1, False),
        ('Meta ads', 'COVID vaccine', 5.68, 5.68, False),
        ('Vaccine lottery', 'Ohio, 2 studies', 49, 68, False),
        ('Flu outreach', 'US seniors', 88, 380, False),
        ('Cash for vaccination', 'Sweden', 400, 400, False)]
money = lambda v: f'${v:.2f}' if v < 10 and v != int(v) else f'${v:g}'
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
f.text(B, ybot + 24 + 26, 'per extra outcome, log scale', size='floor', color=T.mut, anchor='end')
for (lab, sub, lo, hi, ours), yy in ys:
    c = T.ink if ours else T.neu
    f.text(LX, yy + 2, lab, size='label', weight='emph' if ours else 'normal', anchor='end')
    f.text(LX, yy + 26, sub, size='floor', color=T.mut, anchor='end')
    if hi > lo:
        f.line(X(lo), yy - 6, X(hi), yy - 6, color=c, sw=14, cap='round')
    else:
        f.circle(X(lo), yy - 6, 9, fill=c)
    v = money(lo) if hi == lo else f'{money(lo)}–{hi:.2f}'.replace('.00', '') if ours else f'{money(lo)}–{hi:g}'
    f.text(X(hi) + 16, yy + 2, v, size='label' if ours else 'tick', weight='emph' if ours else 'normal',
           color=T.ink if ours else T.mut)
f.text(20, 452, 'Comparators: per extra vaccination, as summarized in Athey et al. (2023), PNAS, p. 2.',
       size='floor', color=T.mut)
f.save('s37-cost-effectiveness-vs-other-campaigns')
