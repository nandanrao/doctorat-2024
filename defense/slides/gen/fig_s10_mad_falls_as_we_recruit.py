"""Slide 10 · MAD falls as we recruit (card f5 · E). The thesis's Figure 2.4 (stratification and other demographic
variables) and Figure B.10 (outcome MAD, weighted and unweighted) on one axis, in percentage points.
Data: defense/data/derived/ch1_mad_outcome.csv (derive/ch1_mad.py, from data/mad/outcome_mad_by_n.csv) (B.10, read exactly from its vector paths) and
strata_demo_mad_by_n.csv (2.4, digitized from the PNG, +-0.05 pp). The weighted outcome line is the result
(heaviest, ink); the stratification line is a targeting check (slate = target); the rest is grey context."""
import house
from house import Fig, T

O = house.read_csv('derived/ch1_mad_outcome.csv', 'ch1_mad.py')
S = house.read_csv('derived/ch1_mad_strata_demo.csv', 'ch1_mad.py')
N = [int(r['n']) for r in O]
assert N == [int(r['n']) for r in S]
SER = {
    'w': [float(r['outcome_mad_weighted_pp']) for r in O],
    'u': [float(r['outcome_mad_unweighted_pp']) for r in O],
    's': [float(r['strata_mad_unweighted_pp']) for r in S],
    'd': [float(r['sociodemo_mad_unweighted_pp']) for r in S],
}

f = Fig(grid=1.2)
x0, x1, y0, y1 = 56, 640, 50, 392
X = Fig.scale(100, 1500, x0, x1)
Y = Fig.scale(2.5, 11, y1, y0)
for v in (3, 5, 7, 9, 11):
    f.line(x0, Y(v), x1, Y(v), color=T.rule, sw=1.5)
    f.text(x0 - 10, Y(v) + 8, str(v), size='tick', color=T.mut, anchor='end')
for n in (100, 500, 1000, 1500):
    f.text(X(n), y1 + 30, f'{n:,}', size='tick', color=T.mut, anchor='mid')
f.text((x0 + x1) / 2, y1 + 60, 'respondents recruited so far', size='tick', color=T.mut, anchor='mid')
f.text(0, 20, 'MAD vs benchmarks, percentage points', size='tick', color=T.mut)


def pts(k):
    return [(X(n), Y(v)) for n, v in zip(N, SER[k])]


f.polyline(pts('d'), color=T.neu, sw=2.5)
f.polyline(pts('u'), color=T.neu, sw=2.5, dash='8 6')
f.polyline(pts('s'), color=T.tgt, sw=3.5)
f.polyline(pts('w'), color=T.ink, sw=5)
f.circle(X(100), Y(SER['w'][0]), 7, fill=T.ink).circle(X(1500), Y(SER['w'][-1]), 7, fill=T.ink)
f.text(X(100) + 16, Y(SER['w'][0]) + 8, f'{SER["w"][0]:.1f}', size='label', weight='emph')

lx = x1 + 18
KW, KG = 26, 8          # line-style key: length, gap to the label


def key(y, label, color, sw, size='tick', weight='normal', text_color=None, dash=None):
    """A short sample of the line, then its label: the same for every series, so each is unambiguous."""
    f.line(lx, y - 5, lx + KW, y - 5, color=color, sw=sw, dash=dash)
    f.text(lx + KW + KG, y, label, size=size, weight=weight, color=text_color or color)


key(Y(SER['d'][-1]) - 18, 'Other demographics', T.neu, 2.5, text_color=T.mut)
key(Y(SER['u'][-1]) + 6, 'Outcomes, unweighted', T.neu, 2.5, text_color=T.mut, dash='8 6')
key(Y(SER['w'][-1]) + 34, f'Outcomes, weighted {SER["w"][-1]:.1f}', T.ink, 5, size='label', weight='emph')
key(Y(SER['s'][-1]) + 2, 'Stratification', T.tgt, 3.5, size='label', weight='emph')
f.text(lx + KW + KG, Y(SER['s'][-1]) + 30, 'variables (targeting check)', size='tick', color=T.tgt)
f.save('s10-mad-falls-as-we-recruit')
