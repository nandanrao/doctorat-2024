"""Slide 26 · Survey outcomes (shared by the Beamer deck and the Marp trial; Marp sets DECK_FIGS): the brainstorm's table-like forest (m4v2.py "A2 · A, extended"),
restored to its original layout and proportions: one column of outcome blocks, row labels on the left,
High − Low and control mean as table columns on the right, small type and generous space.

Canvas 1152 x 560 = the content area of a 1280 x 720 Marp slide, drawn 1:1 (1 px = 1 slide px).
Numbers: same as deck/gen/fig_s26_survey_outcomes.py (thesis tables; 95% CI = b ± 1.96 SE).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('DECK_FONT', 'IBM Plex Sans')
import house
from house import Fig, T
house.FLOOR = 15                       # Marp slides are drawn 1:1; 15 px is the floor on a 1280 x 720 slide

O = [  # name, sub, All, High, Low (b, se, stars), (T x High, FDR p), control mean, scale (pp at the band edge), ticks
    ('Bednet use', 'share of HH members', (0.025, 0.017, ''), (0.067, 0.024, '***'), (-0.016, 0.019, ''), (0.084, 0.006), 0.661, 13, (-10, 0, 10)),
    ('Fever', 'any HH member', (0.007, 0.017, ''), (0.003, 0.020, ''), (0.011, 0.022, ''), (-0.006, 0.820), 0.202, 6.5, (-5, 0, 5)),
    ('Malaria', 'share of HH members', (-0.002, 0.003, ''), (-0.009, 0.004, '**'), (0.005, 0.005, ''), (-0.014, 0.022), 0.016, 1.7, (-1, 0, 1)),
    ('Net retreated', 'any bednet', (0.051, 0.027, '*'), (0.082, 0.036, '**'), (0.021, 0.035, ''), (0.062, 0.249), 0.409, 16, (-10, 0, 10)),
]
ROWS = [('All', T.ink), ('High SES', T.chp), ('Low SES', T.tgt)]
PERIOD = {0: 'During the campaign · panel', 2: 'After the campaign · cross-section'}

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
