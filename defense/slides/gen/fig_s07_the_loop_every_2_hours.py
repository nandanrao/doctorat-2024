"""Slide 7 · The loop, every 2 hours (card f3 · A). Schematic, not data; stands in for the paper's pseudocode.
Each step carries its maths, in the notation of the Setup and Dynamic pricing slides:
  1 read B_h, n_h (spend and completes so far, per stratum)
  2 estimate p̂_h = (B_h + β) / (n_h + κ)                       (body.tex 268-275; adopt/budget.py estimate_price)
  3 re-solve n*_h ∝ W_h σ_h / √p̂_h on the money left           (adopt/budget.py proportional_opt_closed_form)
  4 push p̂_h (n*_h − n_h)^+ to each ad set                      (budget.py: new_spend = max(0, m* − tot) · price)
Cadence is every 2 h in production (the thesis text says every four hours, body.tex 364). Terracotta = the
platform (Meta): the push step writes to Meta ad sets; the estimated price is terracotta as on the slides."""
import math

from house import Fig, T

f = Fig(grid=1.2)
BW, BH = 300, 140
CHP = T.chp.lstrip('#').upper()
P = rf'{{\color{{#{CHP}}}\hat p_h}}'           # the estimated price, terracotta as on the slides (\color is a switch: scope it)
BOX = [  # centre x, centre y, title, maths, line, platform?
    (480, 74, '1 · Read', r'B_h, \;\; n_h', 'spend and completes so far', False),
    (805, 233, '2 · Estimate', P + r' = \frac{B_h+\beta}{n_h+\kappa}', 'a price per stratum', False),
    (480, 392, '3 · Re-solve', r'n_h^* \propto \frac{W_h\,\sigma_h}{\sqrt{' + P + '}}', 'on the money left', False),
    (155, 233, '4 · Push', P + r'\,(n_h^* - n_h)^+', 'budget to each ad set', True),
]
for cx, cy, h, tex, s, plat in BOX:
    top = cy - BH / 2
    f.rect(cx - BW / 2, top, BW, BH, rx=8, fill=T.chp_tint if plat else T.bg,
           stroke=T.chp if plat else T.ink, sw=2.5)
    f.text(cx, top + 30, h, size='label', weight='emph', color=T.chp_dark if plat else T.ink, anchor='mid')
    f.math(cx, top + 74, tex, size='body', valign='middle')
    f.text(cx, top + BH - 14, s, size='tick', color=T.ink if plat else T.mut, anchor='mid')


def curve(x1, y1, qx, qy, x2, y2):
    """Quadratic curve with an arrowhead at (x2, y2), tangent to the curve's end."""
    f.path(f'M{x1},{y1} Q{qx},{qy} {x2},{y2}', stroke=T.ink, sw=2.5)
    a = math.atan2(y2 - qy, x2 - qx); hd = 16
    l = (x2 - hd * math.cos(a) + hd * .45 * math.sin(a), y2 - hd * math.sin(a) - hd * .45 * math.cos(a))
    r = (x2 - hd * math.cos(a) - hd * .45 * math.sin(a), y2 - hd * math.sin(a) + hd * .45 * math.cos(a))
    f.path(f'M{x2},{y2} L{l[0]:.1f},{l[1]:.1f} L{r[0]:.1f},{r[1]:.1f} Z', fill=T.ink)


curve(630, 74, 800, 74, 805, 163)      # read -> estimate
curve(805, 303, 800, 392, 630, 392)    # estimate -> re-solve
curve(330, 392, 160, 392, 155, 303)    # re-solve -> push
curve(155, 163, 160, 74, 330, 74)      # push -> read

f.text(480, 238, 'every 2 h', size='big', weight='emph', anchor='mid')
f.text(480, 272, '12 times a day', size='tick', color=T.mut, anchor='mid')
f.tag_schematic()
f.save('s07-the-loop-every-2-hours')
