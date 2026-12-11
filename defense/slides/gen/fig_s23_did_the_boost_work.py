"""Slide 23 · Did the boost work? (card mr4 · A · Naive vs optimized, per district). Replaces the seaborn histogram
(02-malaria/figures/Optimization.png, from vlab-research/campaigns/descriptives.ipynb cell 185).
Redrawn from the response data as the SLIDES.md note asks: July vs August ONLY (the notebook's "optimized" curve was
cumulative July-August).
Data: malaria-no-more/analysis/analysis/data/final/responses/malaria-no-more.csv (baseline wave 0, one row
per respondent, first response kept), restricted to the 80 study districts in data/raw/final-clusters.csv.
Kutcha = dwelling answer "Kutcha (made of mud, tin, straw)". July = started Jul 23-31 2020 (no dwelling quotas);
August = started Aug 1-31 2020 (quotas on). Per-district shares: data/derived/mnm_kutcha_by_district_month.csv, written by derive/mnm_districts.py.
Not in the thesis (commented out of the malaria chapter); numbers are from the raw baseline responses, before the
thesis's cleaning, so they are close to but not identical to the notebook's (which used its own cleaned frame)."""
import statistics
import house
from house import Fig, T

rows = house.read_csv('derived/mnm_kutcha_by_district_month.csv', 'mnm_districts.py')
S = {p: sorted(float(r['kutcha_share']) for r in rows if r['period'] == p) for p in ('jul', 'aug')}
N = {p: sum(int(r['n']) for r in rows if r['period'] == p) for p in ('jul', 'aug')}


def swarm(vals, X, r):
    """Simple beeswarm: each dot takes the smallest vertical offset that clears the dots already placed."""
    placed = []
    for v in vals:
        x = X(v)
        for k in range(0, 40):
            dy = (k + 1) // 2 * (2 * r + 1) * (1 if k % 2 else -1)
            if all((x - px) ** 2 + (dy - py) ** 2 >= (2 * r + .5) ** 2 for px, py in placed):
                placed.append((x, dy))
                break
    return placed


f = Fig(grid=1.2)
x0, x1 = 250, 930
X = Fig.scale(0, .6, x0, x1)
r = 5.5
f.text(0, 24, 'Share of respondents in kutcha (mud, tin, straw) homes · one dot per district (80)',
       size='tick', color=T.mut)
ROW = [('jul', 'July', 'no dwelling quotas', T.neu, 128), ('aug', 'August', 'quotas on', T.tgt, 292)]
for p, lab, sub, c, yc in ROW:
    f.text(x0 - 30, yc - 2, lab, size='label', weight='emph', color=T.ink if p == 'jul' else c, anchor='end')
    f.text(x0 - 30, yc + 24, sub, size='tick', color=T.mut, anchor='end')
    pts = swarm(S[p], X, r)
    for x, dy in pts:
        f.circle(x, yc + dy, r, fill=c)
    top = yc + min(dy for _, dy in pts) - r - 6
    m = statistics.median(S[p])
    f.line(X(m), top, X(m), yc + max(dy for _, dy in pts) + r + 6, color=T.ink, sw=2.5)
    f.text(X(m), top - 8, f'median {100 * m:.0f}%', size='label', weight='emph',
           color=T.ink if p == 'jul' else c, anchor='mid')
ya = 392
f.line(x0, ya, x1, ya, color=T.rule, sw=1.5)
for t in (0, .1, .2, .3, .4, .5, .6):
    f.line(X(t), ya, X(t), ya + 6, color=T.rule, sw=1.5)
    f.text(X(t), ya + 30, f'{100 * t:.0f}%', size='tick', color=T.mut, anchor='mid')
f.text(0, 450, f'Baseline respondents: July {N["jul"]:,}, August {N["aug"]:,}', size='floor', color=T.mut)
f.save('s23-did-the-boost-work')
