"""Slide 11b · Against the literature, on its own terms. One row per sample, grouped by paper; each group is scored
on the summaries that paper reports, over its own content: Goel 2015 (attitudes vs GSS/Pew; median absolute
difference and RMSE, both from its Table 3), Mercer et al. 2018 / Pew (24 federal benchmarks, average absolute bias
per question), Yeager 2011 (non-demographic benchmarks only, error on the modal category; opt-in panels as mean and
range of seven). Meta = filled ink, Prolific = filled grey (as on slides 11-12), literature = hollow grey.
Median / average = dot; RMSE = diamond, joined to the dot. Left column: questions (answer categories)
each number is computed over, as the paper states them; ours = every outcome the sample was asked. Yeager's
metric scores one category per question, so no categories there.
Data: defense/data/derived/ch1_literature.csv (derive/ch1_literature.py, from survey-sampling-with-ads
analysis-r/14_literature_comparison.R)."""
import house
from house import Fig, T

R = house.read_csv('derived/ch1_literature.csv', 'ch1_literature.py')
num = lambda v: float(v) if v not in ('', 'NA') else None

GROUPS = [
    ('goel', 'Goel et al. 2015', 'attitudes vs GSS/Pew',
     ['GSS vs Pew', 'MTurk, raw', 'MTurk, raking', 'MTurk, MRP', 'Pollfish']),
    ('pew', 'Pew (Mercer et al.) 2018', 'federal benchmarks · per-question mean',
     ['Opt-in, unweighted', 'Opt-in, demographic raking', 'Opt-in, best case']),
    ('yeager', 'Yeager et al. 2011', 'non-demographics vs records · modal category',
     ['Opt-in panels (7)', 'Probability internet', 'Telephone (RDD)']),
]
SHOWN = {'GSS vs Pew': 'GSS vs Pew (gold standard vs gold standard)',
         'MTurk, MRP': 'MTurk, MRP (adds party, ideology, 2012 vote)',
         'Opt-in, best case': 'Opt-in, best case (matching on political vars)',
         'Opt-in panels (7)': 'Opt-in panels (mean, range of 7)'}
OURS = ['Meta (ours)', 'Prolific (ours)']

f = Fig()                                    # 1152 x 560
x0, x1 = 480, 980                            # plot range
cm, cr = 1062, 1140                          # value columns (right-aligned): median/average, RMSE
X = Fig.scale(0, 16, x0, x1)
top, head_h, row_h, gap = 46, 30, 23, 10
n_rows = sum(len(g[3]) + len(OURS) for g in GROUPS)
bottom = top + len(GROUPS) * head_h + n_rows * row_h + (len(GROUPS) - 1) * gap

for v in (0, 4, 8, 12, 16):
    f.line(X(v), top - 6, X(v), bottom, color=T.ink if v == 0 else T.rule, sw=1.5 if v == 0 else 1)
    f.text(X(v), top - 14, f'{v} pp' if v == 16 else str(v), size='tick', color=T.mut, anchor='mid')
cq = x0 - 22                                 # questions (categories) column, right-aligned
f.text(cq, top - 14, 'questions (categories)', size='note', color=T.mut, anchor='end')


def diamond(cx, cy, r, **kw):
    f.path(f'M{cx:.1f},{cy - r:.1f} L{cx + r:.1f},{cy:.1f} L{cx:.1f},{cy + r:.1f} L{cx - r:.1f},{cy:.1f} Z', **kw)


y = top
for key, paper, what, lit in GROUPS:
    rows = {r['sample']: r for r in R if r['panel'] == key}
    y += head_h
    f.text(0, y - 7, paper, size='label', weight='emph')
    wx = house.measure(paper, T.fig_sizes['label'], T.weight_emph) + 14
    assert wx + house.measure(what, T.fig_sizes['note']) < x0 - 12, f'{paper}: description runs into the plot'
    f.text(wx, y - 7, what, size='note', color=T.mut)
    f.text(cm, y - 7, {'goel': 'median', 'pew': 'mean', 'yeager': 'modal'}[key], size='note', color=T.mut, anchor='end')
    if key == 'goel':
        f.text(cr, y - 7, 'RMSE', size='note', color=T.mut, anchor='end')
    for name in lit + OURS:
        r = rows[name]
        v, rm = num(r['value_pp']), num(r['rmse_pp'])
        lo, hi = num(r['lo_pp']), num(r['hi_pp'])
        cy = y + row_h / 2 + 1
        ours, meta = name in OURS, name == 'Meta (ours)'
        col = T.ink if meta else T.mut
        wt = 'emph' if meta else 'normal'
        label = SHOWN.get(name, name)
        nq, nc = int(float(r['n_questions'])), num(r['n_categories'])
        qtxt = f'{nq} ({int(nc)})' if nc is not None and key != 'yeager' else str(nq)
        assert 22 + house.measure(label, T.fig_sizes['tick'], T.weight_emph) < cq - house.measure(qtxt, T.fig_sizes['tick']) - 14, label
        f.text(22, cy + 5, label, size='tick', color=col, weight=wt)
        f.text(cq, cy + 5, qtxt, size='tick', color=col, weight=wt, anchor='end')
        if lo is not None:
            f.line(X(lo), cy, X(hi), cy, color=T.neu_tint, sw=8, cap='round')
        if rm is not None:
            f.line(X(v), cy, X(rm), cy, color=T.ink if meta else T.neu, sw=1.5)
        sty = (dict(fill=T.ink) if meta else dict(fill=T.neu) if ours
               else dict(fill=T.bg, stroke=T.neu, sw=2.5))
        f.circle(X(v), cy, 7.5 if meta else 6.5, **sty)
        if rm is not None:
            diamond(X(rm), cy, 8, **sty)
            f.text(cr, cy + 5, f'{rm:.1f}', size='tick', color=col, weight=wt, anchor='end')
        f.text(cm, cy + 5, f'{v:.1f}', size='tick', color=col, weight=wt, anchor='end')
        y += row_h
    y += gap
f.save('s11b-against-the-literature')
