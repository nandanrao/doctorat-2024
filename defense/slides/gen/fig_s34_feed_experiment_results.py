"""Slide 34 · Feed experiment: results (card m8 · A2, forest plot in the regression house style; the campaign
evaluation's bednet row greyed above as a reference, both on one -16..+16 pp scale).
Data (= slide 35's table and the thesis):
  campaign: tables/bednets_ols.tex col (3) (All: 0.025, 0.017, N 3,900, mean 0.661) and survey_outcomes_bySES.tex
            cols (1)-(2) (High 0.067*** / Low -0.016; T x High 0.084, FDR p 0.006). Outcome: HH share under a net, during.
  feed:     tables/bednets_careseeking_individual.tex cols (1)-(3) (Table B.13): 0.069** / 0.074* / 0.077**;
            T x High -0.006, p 0.911 (conventional); robust SE. Outcome: respondent's own use, HH owns a net.
CI = b +/- 1.96 SE. Moved to notes: the two outcomes differ slightly; care-seeking (backup)."""
import house
from house import Fig, T, HAIR

# label, b, se, stars, control mean, N
FE = house.load_yaml('thesis/feed_experiment.yaml')


def _rows(d):
    return [(lab, d[k]['b'], d[k]['se'], d[k]['stars'], d[k]['control_mean'], d[k]['n'])
            for lab, k in (('All', 'all'), ('High SES', 'high'), ('Low SES', 'low'))]


def _p(d):
    return ('FDR p' if d['inter']['p_kind'] == 'FDR' else 'p') + f" = {d['inter']['p']:.3f}"


PANELS = [(d['name'], d['sub'] + (' · reference' if d['reference'] else ''), _rows(d),
           (round(100 * d['inter']['b'], 1), _p(d)), d['reference']) for d in FE['designs']]

f = Fig(grid=1.2)
LX, PX0, PX1 = 196, 214, 530
X = Fig.scale(-16, 16, PX0, PX1)
CD, CM, CN = 684, 836, 948          # High - Low centre, control mean centre, N right edge
top = 26
f.text((PX0 + PX1) / 2, top, 'effect, pp (95% CI)', size='tick', color=T.mut, anchor='mid')
f.text(CD, top, 'High − Low', size='tick', weight='emph', anchor='mid')
f.text(CM - 6, top, 'control mean', size='tick', color=T.mut, anchor='mid')
f.text(CN, top, 'N', size='tick', color=T.mut, anchor='end')

rh = 34


def grid(y0, y1):
    for v in (-10, 10):
        f.line(X(v), y0, X(v), y1, color=T.rule, sw=HAIR)
    f.line(X(0), y0, X(0), y1, color=T.mut, sw=2)


y = 64
for pi, (name, sub, rows, (dif, dp), ref) in enumerate(PANELS):
    if pi:
        f.line(20, y - 30, 940, y - 30, color=T.rule, sw=HAIR)
    ink = T.neu if ref else T.ink
    f.text(20, y, name, size='label', weight='emph', color=ink)
    f.text(20 + (272 if ref else 216), y, sub, size='tick', color=T.mut)
    y += 36
    grid(y - 18, y + 2 * rh + 18)
    cols = [T.neu, T.chp_ramp[2], T.tgt_ramp[2]] if ref else [T.ink, T.chp, T.tgt]
    ry = []
    for (lab, b, se, st, mean, n), c in zip(rows, cols):
        lo, hi = 100 * (b - 1.96 * se), 100 * (b + 1.96 * se)
        f.text(LX, y + 8, lab, size='tick', anchor='end', color=c, weight='emph' if lab != 'All' else 'normal')
        f.line(X(lo), y, X(hi), y, color=c, sw=3)
        f.circle(X(100 * b), y, 7, fill=c)
        f.text(X(hi) + 9, y + 8, f'{100 * b:+.1f}'.replace('-', '−') + st, size='tick', color=c if ref else T.ink,
               weight='normal' if ref else 'emph')
        f.text(CM, y + 8, f'{100 * mean:.1f}%', size='tick', color=T.neu if ref else T.mut, anchor='mid')
        f.text(CN, y + 8, f'{n:,}', size='tick', color=T.neu if ref else T.mut, anchor='end')
        ry.append(y)
        y += rh
    yc = (ry[1] + ry[2]) / 2
    f.text(CD, yc - 2, f'{dif:+.1f} pp'.replace('-', '−'), size='label', weight='emph', color=ink, anchor='mid')
    f.text(CD, yc + 24, dp, size='tick', color=T.neu if ref else T.mut, anchor='mid')
    y += 50
ybot = y - 50 + 18 - rh + 4
for v in (-10, 0, 10):
    f.text(X(v), ybot + 24, ('−' if v < 0 else '+' if v > 0 else '') + str(abs(v)), size='tick', color=T.mut, anchor='mid')

f.text(20, 428, 'Campaign: ITT, state FE, SE clustered by district, FDR p. Feed: individual + district T, state FE, robust SE.',
       size='floor', color=T.mut)
f.text(20, 452, 'SES split post hoc (median of a PCA index).  * p<0.1  ** p<0.05  *** p<0.01',
       size='floor', color=T.mut)
f.save('s34-feed-experiment-results')
