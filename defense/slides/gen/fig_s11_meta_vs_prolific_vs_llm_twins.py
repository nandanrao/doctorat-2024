"""Slide 11 · Meta vs Prolific vs LLM twins (card f6 · A · price-accuracy plane).
Numbers from the thesis, ch. 1 (01-survey-sampling/body.tex): weighted MAD 6.1 pp Meta, 7.1 pp Prolific,
11.1 pp LLM twins (l. 55, 525, 590); cost per question per respondent $0.32 Meta, $0.10 Prolific,
GSS $3.00 (Goel 2015) to $6.67 (NORC 2024) (l. 57, 557-567). The thesis gives no cost for the twins, so they sit
in a margin column. GSS is the benchmark, so its MAD is 0 by construction."""
import math
from house import Fig, T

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
f.text(0, 20, 'MAD vs benchmarks, pp', size='tick', color=T.mut)

# margin column: no cost reported
mx = 120
f.rect(mx - 100, y0, 200, y1 - y0, fill=T.neu_tint, extra='fill-opacity="0.35"')
f.text(mx, y1 + 30, 'no cost', size='tick', color=T.mut, anchor='mid')
f.text(mx, y1 + 56, 'reported', size='tick', color=T.mut, anchor='mid')
f.circle(mx, Y(11.1), 11, fill=T.bg, stroke=T.neu, sw=3.5)
f.text(mx, Y(11.1) + 44, 'LLM twins', size='label', color=T.mut, anchor='mid')
f.text(mx, Y(11.1) + 74, '11.1', size='label', color=T.mut, anchor='mid')

# Prolific, Meta
f.circle(X(0.10), Y(7.1), 11, fill=T.neu)
f.text(X(0.10) + 20, Y(7.1) - 14, 'Prolific 7.1 · $0.10', size='label', color=T.mut)
f.circle(X(0.32), Y(6.1), 13, fill=T.ink)
f.text(X(0.32) + 22, Y(6.1) + 34, 'Meta 6.1 · $0.32', size='label', weight='emph')

# GSS: the benchmark, a cost range at MAD 0
f.line(X(3.00), Y(0), X(6.67), Y(0), color=T.neu, sw=14, cap='round')
f.text((X(3.00) + X(6.67)) / 2, Y(0) - 50, 'GSS (the benchmark)', size='label', color=T.mut, anchor='mid')
f.text((X(3.00) + X(6.67)) / 2, Y(0) - 22, '$3.00–6.67', size='tick', color=T.mut, anchor='mid')
f.save('s11-meta-vs-prolific-vs-llm-twins')
