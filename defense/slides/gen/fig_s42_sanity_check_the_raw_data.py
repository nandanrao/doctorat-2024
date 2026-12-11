"""Slide 42 · Sanity check: the raw data (card b3 · B3-A4 "One row, one axis: % of possible range").
Eight narrow panels in one row, one per outcome, all on one y-axis: the group mean as % of the outcome's possible
range (0 = lowest score, 100 = highest = the dashed ceiling). Each group is a baseline -> endline slope with 95% CIs.
Two overlay steps:
  -a  control only
  -b  + the two encouraged groups: app used on <=3 days (n=991) and on more than 3 days (n=29, faint, dashed, no CIs)
Data: defense/data/bebbo/pre_post_means.csv (Python port of bebbo/code/pre_post.R; matches thesis Figs E5-E7),
endline respondents, pooled Serbia + Bulgaria; means and CIs are cross-sectional per wave, as in the paper.
Attitude and hostility are already reverse-coded in that file (higher = better), hence "Rejects phys. punishment"
and "Non-hostile practices". Under each panel: change in % of range, control · app <=3 days.
Colour: control = grey, encouraged = ink (the deck's control = grey / treated = ink rule); the 4+ group is faint
ink. No orange/blue: there is no SES or platform meaning here (the brainstorm mockup used blue/orange)."""
import house
from house import Fig, T, HAIR

M = {(r['outcome'], r['group'], int(r['wave'])): r
     for r in house.read_csv('bebbo/pre_post_means.csv', 'bebbo/pre_post_means.py')}
OUT = ['health_knw', 'dev_knw_recog', 'was_breastfed', 'practices_24',
       'confidence', 'attitude', 'practices_agree', 'practices_hostility']
LAB = {'health_knw': ('Vaccine', 'knowledge*'), 'dev_knw_recog': ('Child dev.', 'knowledge'),
       'was_breastfed': ('Breastfed*', ''), 'practices_24': ('Activities,', 'past 24h'),
       'confidence': ('Parenting', 'confidence'), 'attitude': ('Rejects phys.', 'punishment'),
       'practices_agree': ('Positive', 'practices'), 'practices_hostility': ('Non-hostile', 'practices')}
GROUPS = [  # key, legend, colour, x offset, CIs, dashed, opacity
    ('control', 'Control', T.neu, -5, True, False, 1),
    ('treated-low-takeup', 'Encouraged, used app ≤ 3 days', T.ink, 5, True, False, 1),
    ('treated-high-takeup', 'Encouraged, used app > 3 days', T.ink, 0, False, True, 0.4),
]
LEG_N = {'control': 'n = 1,041', 'treated-low-takeup': 'n = 991', 'treated-high-takeup': 'n = 29'}


def pomp(o, v):
    r = M[(o, 'control', 0)]
    lo, hi = float(r['scale_min']), float(r['scale_max'])
    return 100 * (v - lo) / (hi - lo)


def val(o, g, w, col='mean_raw'):
    return pomp(o, float(M[(o, g, w)][col]))


AX, PX0, PX1 = 46, 58, 956          # y-axis labels right edge, panel area
PW = (PX1 - PX0) / len(OUT)
YT, YB, LO, HI = 96, 384, 30, 100   # plot top (= 100%) and bottom (= 30%)
Y = Fig.scale(LO, HI, YB, YT)


def build(step):
    f = Fig(grid=1.2)
    groups = GROUPS[:1] if step == 'a' else GROUPS
    # legend
    lx = 10
    for g, name, c, _, _, dash, op in groups:
        op_attr = f'opacity="{op}"'
        f.line(lx, 16, lx + 26, 16, color=c, sw=3, dash='5 4' if dash else None, extra=op_attr)
        f.circle(lx + 26, 16, 4.5, fill=c if op == 1 else T.neu_tint)
        f.text(lx + 36, 21, name, size='label', weight='emph', color=c if op == 1 else T.mut)
        w = house.measure(name, house.SIZES['label'], T.weight_emph) / f.k
        f.text(lx + 42 + w, 21, LEG_N[g], size='tick', color=T.mut)
        lx += 42 + w + 100
    # y-axis and grid
    for v in range(LO, HI, 10):
        f.line(PX0, Y(v), PX1, Y(v), color=T.rule, sw=HAIR)
        f.text(AX, Y(v) + 5, f'{v}', size='tick', color=T.mut, anchor='end')
    f.line(PX0, Y(100), PX1, Y(100), color=T.ink, sw=2, dash='7 5')
    f.text(AX, Y(100) + 5, '100%', size='tick', weight='emph', anchor='end')
    for i, o in enumerate(OUT):
        p0 = PX0 + i * PW
        cx = p0 + PW / 2
        if i:
            f.line(p0, YT - 4, p0, YB, color=T.rule, sw=HAIR)
        f.text(cx, 52, LAB[o][0], size='tick', weight='emph', anchor='mid')
        f.text(cx, 70, LAB[o][1], size='tick', weight='emph', anchor='mid')
        xb, xe = p0 + 26, p0 + PW - 26
        for g, _, c, dx, ci, dash, op in groups:
            op_attr = f'opacity="{op}"'
            pts = [(xb + dx, Y(val(o, g, 0))), (xe + dx, Y(val(o, g, 1)))]
            if ci:
                for w, (x, _) in enumerate(pts):
                    f.line(x, Y(val(o, g, w, 'lower_raw')), x, Y(val(o, g, w, 'upper_raw')), color=c, sw=2)
            f.line(*pts[0], *pts[1], color=c, sw=3.5 if not dash else 2, dash='5 4' if dash else None,
                   extra=op_attr)
            for x, y in pts:
                f.circle(x, y, 5 if not dash else 4, fill=c if op == 1 else T.neu_tint)
        f.text(xb, YB + 22, 'base', size='tick', color=T.mut, anchor='mid')
        f.text(xe, YB + 22, 'end', size='tick', color=T.mut, anchor='mid')
        # change, in % of range: control · app <=3 days
        ch = [val(o, g, 1) - val(o, g, 0) for g in ('control', 'treated-low-takeup')]
        s = [f'{"+" if d >= 0 else "−"}{abs(d):.0f}' for d in ch]
        if step == 'a':
            f.text(cx, YB + 46, s[0], size='label', weight='emph', color=T.neu, anchor='mid')
        else:
            f.text(cx - 7, YB + 46, s[0], size='label', weight='emph', color=T.neu, anchor='end')
            f.text(cx, YB + 46, '·', size='label', color=T.mut, anchor='mid')
            f.text(cx + 7, YB + 46, s[1], size='label', weight='emph', color=T.ink, anchor='start')
    f.text(10, YB + 76, 'Group mean as % of the possible range (100 = the highest score). Under each panel: change, '
           'base → end. Whiskers: 95% CI.   * parents of 0–2-year-olds only', size='floor', color=T.mut)
    f.save(f's42-sanity-check-the-raw-data-{step}')


for s in ('a', 'b'):
    build(s)
