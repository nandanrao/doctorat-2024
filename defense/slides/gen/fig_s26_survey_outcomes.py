"""Slide 26 · Survey outcomes. THE REFERENCE FIGURE for the kit: the brainstorm's table-like forest (m4v2.py "A2 · A, extended"),
restored to its original layout and proportions: one column of outcome blocks, row labels on the left,
High − Low and control mean as table columns on the right, small type and generous space.

Canvas 1152 x 560 = the content area of a 1280 x 720 Marp slide, drawn 1:1 (1 px = 1 slide px).
Numbers: data/thesis/survey_outcomes.yaml (thesis tables; the slide-27 table reads the same file). 95% CI = b ± 1.96 SE.
"""
import house
from house import Fig, T

SO = house.load_yaml('thesis/survey_outcomes.yaml')
# display only: x-scale (pp at the band edge) and ticks per outcome
SCALE = {'bednet': (13, (-10, 0, 10)), 'fever': (6.5, (-5, 0, 5)), 'malaria': (1.7, (-1, 0, 1)),
         'retreated': (16, (-10, 0, 10))}
est = lambda e: (e['b'], e['se'], e['stars'])
O = [(o['name'], o['sub'], est(o['all']), est(o['high']), est(o['low']), (o['inter']['b'], o['inter']['p_fdr']),
      o['all']['control_mean'], *SCALE[o['key']]) for o in SO['outcomes']]
ROWS = [('All', T.ink), ('High SES', T.chp), ('Low SES', T.tgt)]
PERIOD = {i: SO['periods'][o['period']]['short'] for i, o in enumerate(SO['outcomes'])
          if i == 0 or o['period'] != SO['outcomes'][i - 1]['period']}

f = Fig(1152, 560)
NAME_X, LAB_X, ZERO, HALF = 0, 268, 500, 190
HL_X, CM_X = 800, 990
TOP, BLOCK, ROWH = 64, 108, 22

def sgn(v, d=1):
    return ('+' if v > 0 else '−' if v < 0 else '±') + f'{abs(v):.{d}f}'

# column heads
f.text(ZERO, 22, 'effect of the campaign, percentage points (95% CI)', size=16, color=T.mut, anchor='mid')
f.text(HL_X, 22, 'High − Low', size=16, weight='emph')
f.text(HL_X, 42, 'T × High, FDR p', size=15, color=T.mut)
f.text(CM_X, 22, 'Control', size=16, weight='emph')
f.text(CM_X, 42, 'mean', size=15, color=T.mut)

for i, (name, sub, al, hi, lo, (ic, ip), mean, S, ticks) in enumerate(O):
    y0 = TOP + i * BLOCK + (24 if i >= 2 else 0)
    if i == 2:
        f.line(0, y0 - 24, 1152, y0 - 24, color=T.rule, sw=1.5)
    if i in PERIOD:
        f.text(NAME_X, y0 - (2 if i else 22), PERIOD[i], size=15, color=T.mut)
    sx = lambda v: ZERO + v / S * HALF
    f.text(NAME_X, y0 + 26, name, size=21, weight='emph')
    f.text(NAME_X, y0 + 48, sub, size=16, color=T.mut)
    f.line(ZERO, y0 + 6, ZERO, y0 + 3 * ROWH + 18, color=T.neu, sw=1.2, dash='4 4')
    for r, ((lab, col), (b, se, st)) in enumerate(zip(ROWS, (al, hi, lo))):
        y = y0 + 20 + r * ROWH
        f.text(LAB_X, y + 6, lab, size=17, color=col, anchor='end')
        lo_, hi_ = 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)
        f.line(sx(lo_), y, sx(hi_), y, color=col, sw=2.2)
        f.circle(sx(100 * b), y, 5.5, fill=col)
        f.text(sx(hi_) + 8, y + 5, sgn(100 * b) + st, size=16, color=col)
    ty = y0 + 3 * ROWH + 34
    for t in ticks:
        f.text(sx(t), ty, sgn(t, 0) if t else '0', size=15, color=T.mut, anchor='mid')
    yy = y0 + 20 + ROWH + 6
    f.text(HL_X, yy, f'{sgn(100 * ic)} pp · p = {ip:.3f}', size=17,
           weight='emph' if ip < 0.05 else 'normal', color=T.ink if ip < 0.05 else T.mut)
    f.text(CM_X, yy, f'{100 * mean:.1f}%', size=17, color=T.mut)

f.text(0, 548, 'ITT · OLS (LPM) · state FE · SE clustered by district (79) · SES = median split of a PCA index, post hoc '
       '· High − Low: FDR p', size=15, color=T.mut)
f.save('s26-survey-outcomes')
