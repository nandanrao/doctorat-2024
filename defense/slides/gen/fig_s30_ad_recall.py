"""Slide 30 · Ad recall (card m6 · A · Recall coefficient rows).
Data: thesis table mnmadrecall_ols_heterogeneous (= tables/mnmadrecall.tex, cols 1, 3, 4): T on "recalls seeing a
Malaria No More ad on Facebook", endline Dec 15 - Jan 31. Same numbers as the slide-31 table in main.tex.
95% CI = b +/- 1.96 SE. The High - Low difference (T x High SES = +0.039, p = 0.253) is drawn as a bracket so the
picture cannot be read as "low SES did not see the ads"."""
from house import Fig, T, fmt

ROWS = [  # label, b, se, stars, colour
    ('All', 0.030, 0.014, '**', T.ink),
    ('High SES', 0.047, 0.022, '**', T.chp),
    ('Low SES', 0.010, 0.021, '', T.tgt),
]
f = Fig(grid=1.2)
x0, x1 = 250, 760
X = Fig.scale(-4, 10, x0, x1)
top, step = 112, 108
f.text(x0, 30, 'Recalls seeing a Malaria No More ad: treated − control, pp (95% CI)', size='tick', color=T.mut)
# zero line and ticks
f.line(X(0), top - 34, X(0), top + 2 * step + 30, color=T.mut, sw=1.5, dash='5 5')
for t in (-4, 0, 5, 10):
    f.text(X(t), top + 2 * step + 60, ('+' if t > 0 else '') + fmt(t), size='tick', color=T.mut, anchor='mid')
for i, (lab, b, se, st, c) in enumerate(ROWS):
    y = top + i * step
    lo, hi = 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)
    f.text(x0 - 24, y + 9, lab, size='label', weight='emph', color=c, anchor='end')
    f.line(X(lo), y, X(hi), y, color=c, sw=5, cap='round')
    f.circle(X(100 * b), y, 9, fill=c)
    f.text(X(100 * b), y - 20, f'+{100 * b:.1f}{st}', size='label', weight='emph', color=c, anchor='mid')
# High - Low bracket
bx, y1, y2 = 800, top + step, top + 2 * step
f.path(f'M{bx},{y1} H{bx + 14} V{y2} H{bx}', stroke=T.ink, sw=2)
f.text(bx + 26, (y1 + y2) / 2 - 4, 'difference', size='tick', color=T.ink)
f.text(bx + 26, (y1 + y2) / 2 + 22, 'p = 0.253', size='tick', weight='emph', color=T.ink)
f.text(x0 - 24 - 140, 448, 'Control mean 11.4% · +3.0 pp ≈ +26% · N = 1,492', size='floor', color=T.mut)
f.save('s30-ad-recall')
