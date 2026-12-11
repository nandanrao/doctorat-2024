"""Slide 12 · By domain. Redraw of the thesis's Figure 2.7 (MAD by domain: Meta, Prolific, LLM digital twins) as a
dot plot, in percentage points. Values are the thesis's own, stated in the text (01-survey-sampling/body.tex 529)
and printed on the bars of Figure 2.7 (viz-brainstorm/paper/f_mad_dom.png); MAD x 100.
Encoding as on slide 11: Meta = filled ink, Prolific = filled grey, LLM twins = hollow grey."""
from house import Fig, T

ROWS = [('Past voting', .033, .093, .095), ('Privacy concerns', .041, .057, .105),
        ('Life satisfaction', .049, .064, .156), ('Socioeconomic status', .050, .059, .032),
        ('Social attitudes', .070, .062, .115), ('Internet use', .088, .067, .100),
        ('Trust', .105, .107, .126)]
f = Fig(grid=1.2)
x0, x1, top, step = 304, 940, 76, 46
X = Fig.scale(0, 16, x0, x1)
yb = top + len(ROWS) * step - 14
for v in (0, 4, 8, 12, 16):
    f.line(X(v), top - 24, X(v), yb, color=T.rule, sw=1.5)
    f.text(X(v), yb + 28, str(v), size='tick', color=T.mut, anchor='mid')
f.text((x0 + x1) / 2, yb + 56, 'MAD vs benchmarks, percentage points', size='tick', color=T.mut, anchor='mid')
# series key, direct, above the first row
ky = 22
f.circle(X(0) + 11, ky - 7, 11, fill=T.ink).text(X(0) + 30, ky, 'Meta', size='tick', weight='emph')
f.circle(X(0) + 131, ky - 7, 10, fill=T.neu).text(X(0) + 150, ky, 'Prolific', size='tick', color=T.mut)
f.circle(X(0) + 261, ky - 7, 10, fill=T.bg, stroke=T.neu, sw=3).text(X(0) + 280, ky, 'LLM twins', size='tick',
                                                                     color=T.mut)
for i, (lab, m, p, l) in enumerate(ROWS):
    y = top + i * step
    f.text(x0 - 22, y + 8, lab, size='label', anchor='end')
    a, b = min(m, p, l) * 100, max(m, p, l) * 100
    f.line(X(a), y, X(b), y, color=T.neu_tint, sw=4)
    f.circle(X(l * 100), y, 10, fill=T.bg, stroke=T.neu, sw=3)
    f.circle(X(p * 100), y, 10, fill=T.neu)
    f.circle(X(m * 100), y, 11, fill=T.ink)
f.save('s12-by-domain')
