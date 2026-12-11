"""Slide 44 · Retention: our users vs the wild (card b4 · B4-A2, after-the-fact Bebbo app analytics).
Data: data/thesis/bebbo_retention.yaml (numbers as on the brainstorm card, viz-brainstorm/gen/b4a2.py): thesis tables "App Engagement (30 days)" and
"App Retention Funnel (Non Study)", body.tex l.290-296; Bebbo BigQuery export bq-results-retention-funnel-2024-04.csv.
  Left  (first 30 days, % of downloaders): our study n = 561: 100 / 54.4 / 23.4 / 5.2;
                                           the wild n = 42,281: 100 / 26.8 / 13.8 / 5.2.
  Right (the wild, any learning event >= N days after first open): 1 d 20.3, 30 d 16.1, 60 d 13.6, 90 d 11.5.
        The card's "downloaded 100" and "used 29.1" points are cut: "used" here (ever) differs from the left
        panel's "used" (within 30 days, 26.8) and would invite a comparison the definitions do not support.
Colour: our study = ink, the wild = grey dashed. Neither is SES nor the ad platform, so no semantic hue."""
import house
from house import Fig, T, HAIR

BR = house.load_yaml('thesis/bebbo_retention.yaml')
OURS = BR['first30']['ours']['pct']
WILD = BR['first30']['wild']['pct']
RET = list(zip(BR['retention_wild']['days'], BR['retention_wild']['pct']))

f = Fig(grid=1.2)
yt, yb = 56, 396
Y = Fig.scale(0, 100, yb, yt)
DASH = '9 6'


def yaxis(x0, x1):
    for v in (0, 50, 100):
        f.line(x0, Y(v), x1, Y(v), color=T.rule, sw=HAIR)
        f.text(x0 - 10, Y(v) + 8, f'{v}%', size='tick', color=T.mut, anchor='end')


# ---- left: first 30 days
L0, L1 = 92, 520
yaxis(L0, L1)
f.text(L0, 26, 'First 30 days, % of downloaders', size='tick', weight='emph')
xs = [L0 + 62 + i * (L1 - L0 - 112) / 3 for i in range(4)]
for x, lab in zip(xs, ['downloaded', 'used', '> 1 day', '> 3 days']):
    f.text(x, yb + 30, lab, size='tick', color=T.mut, anchor='mid')
f.polyline(list(zip(xs, map(Y, WILD))), color=T.neu, sw=3.5, dash=DASH)
f.polyline(list(zip(xs, map(Y, OURS))), color=T.ink, sw=3.5)
for x, a, b in zip(xs, OURS, WILD):
    f.circle(x, Y(b), 6, fill=T.neu)
    f.circle(x, Y(a), 6, fill=T.ink)
for i in (1, 2):
    f.text(xs[i] + 14, Y(OURS[i]) - 8, f'{OURS[i]:.1f}%', size='label', weight='emph')
    f.text(xs[i], Y(WILD[i]) + 36, f'{WILD[i]:.1f}%', size='label', weight='emph', color=T.mut, anchor='mid')
f.text(xs[3] + 14, Y(5.2) + 9, '5.2%', size='label', weight='emph')
f.text(xs[3] + 14, Y(5.2) - 22, 'both', size='tick', color=T.mut)
# direct series labels next to the first segment
f.text(xs[0] + 66, Y(86), 'our study', size='label', weight='emph')
f.text(xs[0] + 34, Y(38), 'the wild', size='label', weight='emph', color=T.mut, anchor='end')

# ---- right: the wild, coming back later
R0, R1 = 700, 935
yaxis(R0, R1)
f.text(R0 - 64, 26, 'The wild: came back after…', size='tick', weight='emph', color=T.mut)
X = Fig.scale(1, 90, R0 + 30, R1 - 30)
pts = [(X(d), Y(v)) for d, v in RET]
f.polyline(pts, color=T.neu, sw=3.5, dash=DASH)
for (d, v), (x, y) in zip(RET, pts):
    f.circle(x, y, 6, fill=T.neu)
    f.text(x, yb + 30, f'{d} d', size='tick', color=T.mut, anchor='mid')
f.text(pts[0][0], pts[0][1] - 16, '20.3%', size='label', weight='emph', color=T.mut, anchor='mid')
f.text(pts[-1][0], pts[-1][1] - 16, '11.5%', size='label', weight='emph', color=T.mut, anchor='mid')
f.save('s44-retention-our-users-vs-the-wild')
