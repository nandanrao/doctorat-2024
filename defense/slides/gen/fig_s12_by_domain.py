"""Slide 12 · By domain. The thesis's Figure 2.7 (MAD by domain: Meta, Prolific, LLM digital twins), kept as the
paper draws it, grouped bars per domain in the paper's domain order, values printed on the bars; in percentage
points, house style. Values are the thesis's own, stated in the text (01-survey-sampling/body.tex 529) and printed
on the bars of Figure 2.7 (viz-brainstorm/paper/f_mad_dom.png); MAD x 100.
Encoding as on slide 11: Meta = filled ink, Prolific = filled grey, LLM twins = hollow grey."""
import house
from house import Fig, T

ROWS = [(r['domain'], r['meta'], r['prolific'], r['twins']) for r in house.load_yaml('thesis/ch1_by_domain.yaml')['rows']]
f = Fig()                                    # 1152 x 560 px, 1:1 with the slide
x0, x1, y0, y1 = 64, 1140, 470, 56           # plot box: left, right, baseline, top
Y = Fig.scale(0, 16, y0, y1)
for v in (0, 4, 8, 12, 16):
    f.line(x0, Y(v), x1, Y(v), color=T.ink if v == 0 else T.rule, sw=2 if v == 0 else 1)
    f.text(x0 - 12, Y(v) + 5, str(v), size='tick', color=T.mut, anchor='end')
f.text(0, 18, 'MAD vs benchmarks, percentage points', size='tick', color=T.mut)

# series key, top right
SER = [('Meta', dict(fill=T.ink), T.ink, 'emph'),
       ('Prolific', dict(fill=T.neu), T.mut, 'normal'),
       ('LLM twins', dict(fill=T.bg, stroke=T.neu, sw=2.5), T.mut, 'normal')]
kx = x1 - 330
for name, sty, col, w in SER:
    f.rect(kx, 6, 16, 16, rx=2, **sty)
    f.text(kx + 24, 20, name, size='tick', color=col, weight=w)
    kx += 112

gw = (x1 - x0) / len(ROWS)                   # one group per domain
bw, gap = 38, 6                              # bar width, gap between bars in a group
for i, (dom, *vals) in enumerate(ROWS):
    cx = x0 + gw * (i + 0.5)
    for j, ((name, sty, col, w), v) in enumerate(zip(SER, vals)):
        pp = v * 100
        bx = cx + (j - 1) * (bw + gap) - bw / 2
        f.rect(bx, Y(pp), bw, Y(0) - Y(pp), **sty)
        f.text(bx + bw / 2, Y(pp) - 8, f'{pp:.1f}', size='note', color=T.ink if j == 0 else T.mut,
               weight='emph' if j == 0 else 'normal', anchor='mid')
    words = dom.split(' ', 1)                # two-line domain labels under each group
    f.text(cx, y0 + 30, words[0], size='label', anchor='mid')
    if len(words) > 1:
        f.text(cx, y0 + 52, words[1], size='label', anchor='mid')
f.save('s12-by-domain')
