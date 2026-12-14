"""Slide 11 · Meta vs Prolific vs LLM twins (card f6 · A · price-accuracy plane).
MAD: corrected re-analysis of 2026-12-14 (analysis-r/output/mad_table.csv, overall_common_no_internet, weighted):
5.9 pp Meta, 6.6 pp Prolific, 11.2 pp LLM twins (thesis: 6.1 / 7.1 / 11.1 over all items). From the thesis, ch. 1
(01-survey-sampling/body.tex): cost per question per respondent $0.32 Meta, $0.10 Prolific,
GSS $3.00 (Goel 2015) to $6.67 (NORC 2024) (l. 57, 557-567). The thesis gives no cost for the twins, so they sit
in a margin column. GSS is the benchmark, so its MAD is 0 by construction."""
import math
import house
from house import Fig, T

D = house.load_yaml('thesis/ch1_comparison.yaml')
ME, PR, TW, G = D['meta'], D['prolific'], D['llm_twins'], D['gss']

f = Fig(grid=1.2)
x0, x1, y0, y1 = 250, 930, 40, 380
lo, hi = math.log10(0.05), math.log10(10)
X = lambda v: x0 + (x1 - x0) * (math.log10(v) - lo) / (hi - lo)
Y = Fig.scale(0, 12, y1, y0)
for v in (0, 4, 8, 12):
    f.line(x0, Y(v), x1, Y(v), color=T.rule if v else T.mut, sw=1.5)
    f.text(x0 - 12, Y(v) + 8, str(v), size='tick', color=T.mut, anchor='end')
for v, s in ((0.1, '$0.10'), (1, '$1'), (10, '$10')):
    f.text(X(v), y1 + 30, s, size='tick', color=T.mut, anchor='mid')
f.text((x0 + x1) / 2, y1 + 60, 'cost per question per respondent (log scale)', size='tick', color=T.mut,
       anchor='mid')
f.text(0, 20, 'MAD vs benchmarks, pp · internet-use items excluded', size='tick', color=T.mut)

# margin column: no cost reported
mx = 120
f.rect(mx - 100, y0, 200, y1 - y0, fill=T.neu_tint, extra='fill-opacity="0.35"')
f.text(mx, y1 + 30, 'no cost', size='tick', color=T.mut, anchor='mid')
f.text(mx, y1 + 56, 'reported', size='tick', color=T.mut, anchor='mid')
f.circle(mx, Y(TW['mad']), 11, fill=T.bg, stroke=T.neu, sw=3.5)
f.text(mx, Y(TW['mad']) + 44, 'LLM twins', size='label', color=T.mut, anchor='mid')
f.text(mx, Y(TW['mad']) + 74, f"{TW['mad']:.1f}", size='label', color=T.mut, anchor='mid')

# Prolific, Meta
f.circle(X(PR['cost']), Y(PR['mad']), 11, fill=T.neu)
f.text(X(PR['cost']) + 20, Y(PR['mad']) - 14, f"Prolific {PR['mad']:.1f} · ${PR['cost']:.2f}", size='label', color=T.mut)
f.circle(X(ME['cost']), Y(ME['mad']), 13, fill=T.ink)
f.text(X(ME['cost']) + 22, Y(ME['mad']) + 34, f"Meta {ME['mad']:.1f} · ${ME['cost']:.2f}", size='label', weight='emph')

# GSS: the benchmark, a cost range at MAD 0
f.line(X(G['cost_lo']), Y(0), X(G['cost_hi']), Y(0), color=T.neu, sw=14, cap='round')
f.text((X(G['cost_lo']) + X(G['cost_hi'])) / 2, Y(0) - 50, 'GSS (the benchmark)', size='label', color=T.mut, anchor='mid')
f.text((X(G['cost_lo']) + X(G['cost_hi'])) / 2, Y(0) - 22, f"${G['cost_lo']:.2f}–{G['cost_hi']:.2f}", size='tick', color=T.mut, anchor='mid')
f.save('s11-meta-vs-prolific-vs-llm-twins')
