"""Slide 7 · The loop, every 2 hours (card f3 · A). Schematic, not data.
Source: adopt/budget.py get_budget_lookup (closed form on the remaining budget, counts so far); cadence is
every 2 h in production (the thesis text says every four hours, body.tex 364). Terracotta = the platform (Meta):
the push step writes to Meta ad sets. Everything else is ink."""
from house import Fig, T

f = Fig(grid=1.2)
BW, BH = 300, 96
BOX = [  # centre x, centre y, title, line, platform?
    (480, 52, '1 · Read', 'spend and completes', False),
    (800, 228, '2 · Estimate', 'a price per stratum', False),
    (480, 404, '3 · Re-solve', 'n proportional to Wσ/√price', False),
    (160, 228, '4 · Push', 'budgets to Meta', True),
]
for cx, cy, h, s, plat in BOX:
    f.rect(cx - BW / 2, cy - BH / 2, BW, BH, rx=8, fill=T.chp_tint if plat else T.bg,
           stroke=T.chp if plat else T.ink, sw=2.5)
    f.text(cx, cy - 6, h, size='label', weight='emph', color=T.chp_dark if plat else T.ink, anchor='mid')
    f.text(cx, cy + 26, s, size='tick', color=T.ink if plat else T.mut, anchor='mid')


def curve(x1, y1, qx, qy, x2, y2):
    """Quadratic curve with an arrowhead at (x2, y2), tangent to the curve's end."""
    import math
    f.path(f'M{x1},{y1} Q{qx},{qy} {x2},{y2}', stroke=T.ink, sw=2.5)
    a = math.atan2(y2 - qy, x2 - qx); hd = 16
    l = (x2 - hd * math.cos(a) + hd * .45 * math.sin(a), y2 - hd * math.sin(a) - hd * .45 * math.cos(a))
    r = (x2 - hd * math.cos(a) - hd * .45 * math.sin(a), y2 - hd * math.sin(a) + hd * .45 * math.cos(a))
    f.path(f'M{x2},{y2} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z', fill=T.ink)


curve(636, 52, 790, 52, 800, 176)      # read -> estimate
curve(800, 280, 790, 404, 636, 404)    # estimate -> re-solve
curve(324, 404, 170, 404, 160, 280)    # re-solve -> push
curve(160, 176, 170, 52, 324, 52)      # push -> read

f.text(480, 238, 'every 2 h', size='big', weight='emph', anchor='mid')
f.text(480, 272, '12 times a day', size='tick', color=T.mut, anchor='mid')
f.tag_schematic()
f.save('s07-the-loop-every-2-hours')
