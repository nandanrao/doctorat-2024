"""Slide 39 · Who used the app (card b2 · A · Funnel bars). Reference figure for the house kit.
Data: data/thesis/bebbo_funnel.yaml (thesis ch3 Treatment Takeup table, Pooled)."""
import house
from house import Fig, T, fmt

BF = house.load_yaml('thesis/bebbo_funnel.yaml')
ROWS = [(s['label'], s['n'], s.get('pct_label')) for s in BF['steps']]
f = Fig(grid=1.2)
x0, x1, top, step, bh = 300, 800, 30, 78, 34
sx = Fig.scale(0, ROWS[0][1], x0, x1)
for i, (lab, n, pct) in enumerate(ROWS):
    y = top + i * step
    f.text(x0 - 16, y + bh * .5 + 9, lab, size='label', anchor='end')
    f.rect(x0, y, x1 - x0, bh, fill=T.neu_tint)                 # the 1,020 who were asked
    f.rect(x0, y, sx(n) - x0, bh, fill=T.ink)
    f.text(max(sx(n), x0) + 12 if n < 900 else x1 + 12, y + bh * .5 + 9,
           fmt(n) + (f' · {pct}' if pct else ''), size='label', weight='emph')
f.text(x0, top + 5 * step + 14, BF['gone_after_day1']['label'], size='tick', color=T.mut)
f.save('s39-who-used-the-app')
