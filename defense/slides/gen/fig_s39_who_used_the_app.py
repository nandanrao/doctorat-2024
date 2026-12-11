"""Slide 39 · Who used the app (card b2 · A · Funnel bars). Reference figure for the house kit.
Data: thesis ch3 (Bebbo) uptake numbers, as on the brainstorm card."""
from house import Fig, T, fmt, LABEL

ROWS = [('Asked to use the app', 1020, None), ('Downloaded', 561, '55%'),
        ('Used it at least once', 305, '29.9%'), ('More than 1 day', 131, '12.8%'),
        ('More than 3 days', 29, '2.8%')]
f = Fig(grid=1.2)
x0, x1, top, step, bh = 300, 800, 30, 78, 34
sx = Fig.scale(0, 1020, x0, x1)
for i, (lab, n, pct) in enumerate(ROWS):
    y = top + i * step
    f.text(x0 - 16, y + bh * .5 + 9, lab, size='label', anchor='end')
    f.rect(x0, y, x1 - x0, bh, fill=T.neu_tint)                 # the 1,020 who were asked
    f.rect(x0, y, sx(n) - x0, bh, fill=T.ink)
    f.text(max(sx(n), x0) + 12 if n < 900 else x1 + 12, y + bh * .5 + 9,
           fmt(n) + (f' · {pct}' if pct else ''), size='label', weight='emph')
f.text(x0, top + 5 * step + 14, '76% of downloaders gone after day 1', size='tick', color=T.mut)
f.save('s39-who-used-the-app')
