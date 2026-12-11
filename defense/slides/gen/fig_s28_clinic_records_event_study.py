"""Slide 28 · Clinic records: event study (thesis Figure B.5, fig:incidence; viz-brainstorm/paper/f_incid.png).
Data: DIGITIZED from the thesis's vector figure thesis/chapters/02-malaria/figures/incidence_dd_trends.pdf (Stata
coefplot). The underlying HMIS regression output is not in the repo; the do-file that made an earlier version is
~/Documents/malaria-no-more/analysis/analysis/clusters_subdistricts_Feb2023.do. Point estimates are the figure's own
printed labels; the 95% CI endpoints were read from the PDF's path coordinates (pdftocairo -svg, y-axis calibrated
on its tick marks: 5.307 pt per case, 0 at y = 106.04), so they are exact to ~0.02 cases. Each panel is one
regression of monthly cases per million on T x period (omitted: Jul-Aug 2020), subdistrict and period FE, district
controls x period, SE clustered by district. Overall: point, CI symmetric about it (checked)."""
from house import Fig, T

P = ['Apr–Jun', 'Jul–Aug', 'Sep–May']
# name, colour, [(b, lo, hi, stars) per period]; Jul-Aug is the omitted period (0)
PANELS = [
    ('All facilities', T.ink, [(-5.62, -21.04, 9.80, ''), (0, 0, 0, ''), (-9.97, -26.23, 6.30, '')]),
    ('Urban', T.chp, [(-1.42, -12.75, 9.90, ''), (0, 0, 0, ''), (-9.13, -17.65, -0.62, '**')]),
    ('Rural', T.tgt, [(-3.16, -16.81, 10.49, ''), (0, 0, 0, ''), (-2.31, -18.56, 13.94, '')]),
]
f = Fig(grid=1.2)
y0, y1 = 70, 380
Y = Fig.scale(15, -27, y0, y1)
left, pw, gap = 62, 280, 18
f.text(0, 24, 'Malaria cases per million per month, treated − control (95% CI)', size='tick', color=T.mut)
for t in (-20, -10, 0, 10):
    f.text(left - 12, Y(t) + 7, ('+' if t > 0 else '') + str(t).replace('-', '−'), size='tick', color=T.mut, anchor='end')
for i, (name, c, pts) in enumerate(PANELS):
    x0 = left + i * (pw + gap)
    X = lambda k: x0 + 46 + k * (pw - 92) / 2
    f.text(x0 + pw / 2, y0 - 10, name, size='label', weight='emph', color=c, anchor='mid')
    f.line(x0, Y(0), x0 + pw, Y(0), color=T.rule, sw=1.5)
    for t in (-20, -10, 10):
        f.line(x0, Y(t), x0 + pw, Y(t), color=T.rule, sw=1, dash='2 4')
    xc = (X(1) + X(2)) / 2                                     # campaign starts (Aug 19)
    f.line(xc, y0 + 6, xc, y1, color=T.mut, sw=1.5, dash='6 5')
    f.polyline([(X(k), Y(b)) for k, (b, *_) in enumerate(pts)], color=c, sw=3)
    for k, (b, lo, hi, st) in enumerate(pts):
        if k == 1:
            f.circle(X(k), Y(0), 7, fill=T.bg, stroke=c, sw=2.5)
            continue
        f.line(X(k), Y(lo), X(k), Y(hi), color=c, sw=3)
        for yy in (lo, hi):
            f.line(X(k) - 6, Y(yy), X(k) + 6, Y(yy), color=c, sw=2)
        f.circle(X(k), Y(b), 7, fill=c)
        s = f'{b:.1f}'.replace('-', '−') + st
        if k == 2:
            f.text(X(k) + 12, Y(b) + 9, s, size='label', weight='emph', color=c)
    for k, lab in enumerate(P):
        f.text(X(k), y1 + 28, lab, size='tick', color=T.mut if k != 1 else T.ink, anchor='mid')
    if i == 0:
        f.text(xc + 8, y0 + 22, 'ads start', size='floor', color=T.mut)
f.text(0, 450, 'HMIS, 2020–21; Jul–Aug = reference period. Read from the paper figure (Figure B.5).',
       size='floor', color=T.mut)
f.save('s28-clinic-records-event-study')
