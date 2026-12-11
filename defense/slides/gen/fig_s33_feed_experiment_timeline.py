"""Slide 33 · Feed experiment: timeline (card m7 · A2, swimlanes on a calendar), three overlay steps:
  -a  the national campaign is over; the baseline survey asks "OK to contact you again?"
  -b  randomize; treated get two weeks of MNM ads in their feeds, control gets nothing
  -c  two quiet weeks, then the follow-up survey in both arms (N = 1,542)
Data: thesis ch2 body.tex: campaign Aug 19 2020 - Jan 6 2021 (l. 190); cross-section Jan - late Mar 2021, top-up in
March (l. 190, 532); ads two weeks in Mar-Apr 2021, 4.9 per person; follow-up two weeks later, N = 1,542 (l. 42, 532-534).
Schematic: the thesis gives months only for the flight and follow-up; day positions follow the brainstorm (m7v2.py).
Treated = filled ink, control = hollow grey, as on the campaign maps."""
from house import Fig, T

L0, K, R1 = 250, 520, 945            # Aug 1 2020 .. Mar 1 2021 compressed into L0..K; Mar 1 .. May 15 2021 into K..R1


def x(d):                            # d = days from Jan 1 2021
    return L0 + (K - L0) * (d + 153) / 212 if d <= 59 else K + (R1 - K) * (d - 59) / 75


LANES = {'camp': 92, 'base': 162, 'trt': 238, 'ctl': 308, 'fu': 380}
NAMES = {'camp': 'National ads', 'base': 'Baseline', 'trt': 'Treatment', 'ctl': 'Control', 'fu': 'Follow-up'}
BH = 36                              # bar height


def draw(step):
    f = Fig(grid=1.2)
    # calendar
    for d, m in [(-153, 'Aug 2020'), (-61, 'Nov'), (0, "Jan '21"), (59, 'Mar'), (90, 'Apr'), (120, 'May')]:
        f.line(x(d), 44, x(d), 410, color=T.rule, sw=1.5)
        f.text(x(d) + 5, 34, m, size='tick', color=T.mut)
    f.text((x(-153) + K) / 2 + 30, 430, '← compressed', size='floor', color=T.mut, anchor='mid', italic=True)
    shown = ['camp', 'base'] + (['trt', 'ctl'] if step >= 1 else []) + (['fu'] if step >= 2 else [])
    for k in shown:
        f.text(L0 - 16, LANES[k] + 9, NAMES[k], size='label', anchor='end',
               weight='emph' if k in ('trt', 'fu') else 'normal', color=T.mut if k == 'camp' else T.ink)
    # national campaign, over before anything starts
    y = LANES['camp']
    f.rect(x(-135), y - BH / 2, x(5) - x(-135), BH, fill=T.neu, rx=4)
    f.text(x(5) + 12, y + 8, 'ended Jan 6', size='tick', color=T.mut)
    # baseline: cross-section survey Jan - late March, incl. the March top-up
    y = LANES['base']
    f.rect(x(0), y - BH / 2, x(78) - x(0), BH, fill=T.neu_tint, rx=4)
    f.text(x(0) + 10, y + 8, 'survey + opt-in', size='tick')
    if step >= 1:
        ax = x(80)
        f.path(f'M{ax},{y - 15} l15,15 l-15,15 l-15,-15 Z', fill=T.ink)
        f.text(ax + 24, y + 9, 'randomize', size='label', weight='emph')
        f.line(ax, y + 15, ax, LANES['ctl'] - BH / 2, color=T.ink, sw=2, dash='4 5')
        t0, t1 = x(81), x(95)
        yt = LANES['trt']
        f.rect(t0, yt - BH / 2, t1 - t0, BH, fill=T.ink, rx=4)
        for i in range(5):                              # ~5 ads each (4.9 per person)
            f.rect(t0 + 12 + i * (t1 - t0 - 30) / 4, yt - 9, 6, 18, fill=T.bg)
        f.text(t0 - 26, yt - 3, 'MNM ads, 2 weeks', size='label', weight='emph', anchor='end')
        f.text(t0 - 26, yt + 22, '90% reached · 4.9 ads each', size='tick', color=T.mut, anchor='end')
        yc = LANES['ctl']
        f.rect(t0, yc - BH / 2, t1 - t0, BH, fill='none', stroke=T.neu, sw=2.5, rx=4, extra='stroke-dasharray="7 5"')
        f.text(t0 - 26, yc + 9, 'no ads at all', size='label', anchor='end', color=T.mut)
    if step >= 2:
        f0, f1 = x(109), x(122)
        ya = LANES['trt']
        f.arrow(x(95) + 4, ya, f0 - 4, ya, sw=2.5, head=12)
        f.arrow(f0 - 4, ya, x(95) + 4, ya, sw=2.5, head=12)
        f.text((x(95) + f0) / 2, ya - 12, '2 weeks', size='tick', anchor='mid')
        yf = LANES['fu']
        f.rect(f0, yf - BH / 2, f1 - f0, BH, fill=T.mut, rx=4)
        f.text(f0 - 16, yf + 9, 'both arms · N = 1,542', size='label', weight='emph', anchor='end')
    f.tag_schematic()
    f.save('s33-feed-experiment-timeline-' + 'abc'[step])


for s in range(3):
    draw(s)
