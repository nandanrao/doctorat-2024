"""Slide 30 · Ad recall (card m6 · A · Recall coefficient rows).
Data: data/thesis/ad_recall.yaml (thesis tables/mnmadrecall.tex, cols 1, 3, 4; the slide-31 table reads the same file): T on "recalls seeing a
Malaria No More ad on Facebook", endline Dec 15 - Jan 31. Same numbers as the slide-31 table in main.tex.
95% CI = b +/- 1.96 SE. The High - Low difference (T x High SES = +0.039, p = 0.253) is drawn as a bracket so the
picture cannot be read as "low SES did not see the ads". Right: control mean, relative change (b / control mean)
and N per row, as a small table."""
import house
from house import Fig, T, fmt

AR = house.load_yaml('thesis/ad_recall.yaml')
ROWS = [(lab, AR[k]['b'], AR[k]['se'], AR[k]['stars'], c, AR[k])  # label, b, se, stars, colour, entry
        for lab, k, c in (('All', 'all', T.ink), ('High SES', 'high', T.chp), ('Low SES', 'low', T.tgt))]
f = Fig(grid=1.2)
x0, x1 = 170, 560
X = Fig.scale(-4, 10, x0, x1)
top, step = 112, 108
f.text(x0, 30, 'Recalls seeing a Malaria No More ad', size='label', weight='emph')
f.text(x0, 56, 'treated − control, pp (95% CI)', size='tick', color=T.mut)
# zero line and ticks
f.line(X(0), top - 34, X(0), top + 2 * step + 30, color=T.mut, sw=1.5, dash='5 5')
for t in (-4, 0, 5, 10):
    f.text(X(t), top + 2 * step + 60, ('+' if t > 0 else '') + fmt(t), size='tick', color=T.mut, anchor='mid')
for i, (lab, b, se, st, c, e) in enumerate(ROWS):
    y = top + i * step
    lo, hi = 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)
    f.text(x0 - 24, y + 9, lab, size='label', weight='emph', color=c, anchor='end')
    f.line(X(lo), y, X(hi), y, color=c, sw=5, cap='round')
    f.circle(X(100 * b), y, 9, fill=c)
    f.text(X(100 * b), y - 20, f'+{100 * b:.1f}{st}', size='label', weight='emph', color=c, anchor='mid')
# High - Low bracket
bx, y1, y2 = 590, top + step, top + 2 * step
f.path(f'M{bx},{y1} H{bx + 14} V{y2} H{bx}', stroke=T.ink, sw=2)
f.text(bx + 26, (y1 + y2) / 2 - 4, 'difference', size='tick', color=T.ink)
f.text(bx + 26, (y1 + y2) / 2 + 22, f"p = {AR['inter']['p']:.3f}", size='tick', weight='emph', color=T.ink)
# the context, as a small table to the right: control mean, relative change, N
COLS = [(750, 'Control mean'), (850, 'Relative'), (925, 'N')]
f.line(700, top - 50, 960, top - 50, color=T.ink, sw=1.5)
for cx, h in COLS:
    f.text(cx, top - 62, h, size='tick', color=T.mut, anchor='mid')
for i, (lab, b, se, st, c, e) in enumerate(ROWS):
    y = top + i * step + 9
    f.text(750, y, f"{100 * e['control_mean']:.1f}%", size='label', anchor='mid')
    f.text(850, y, f"+{100 * b / e['control_mean']:.0f}%", size='label', weight='emph', color=c, anchor='mid')
    f.text(925, y, fmt(e['n']), size='label', anchor='mid')
f.text(x0 - 150, 446, 'OLS (linear probability), state fixed effects only, SE clustered by district · endline survey, '
       'Dec 15, 2020 – Jan 31, 2021', size='floor', color=T.mut)
f.text(x0 - 150, 464, 'High / Low SES: the same regression on each half; difference: T × High SES in the pooled regression',
       size='floor', color=T.mut)
f.save('s30-ad-recall')
