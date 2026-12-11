"""Slide 43 · The ceiling problem (card b3 · B3-D · share already at the maximum).
Data: defense/data/bebbo/pre_post_means_dist.csv, group = all (control + both treated groups pooled), endline
respondents, pooled Serbia + Bulgaria. One bar per outcome x wave: the score distribution; the ink segment is the
share at the maximum possible score, lighter grey = further below the maximum.
Cut to notes: what "max" means per outcome, the control-only shares, the sample sizes.
No group is compared, so no semantic hue: ink + teal-grey ramp only."""
import house
from collections import defaultdict
from house import Fig, T

DIST = defaultdict(list)
for r in house.read_csv('bebbo/pre_post_means_dist.csv', 'bebbo/pre_post_means.py'):
    if r['group'] == 'all':
        DIST[(r['outcome'], int(r['wave']))].append((float(r['value']), float(r['share'])))
ROWS = [('health_knw', 'Vaccine knowledge*'), ('dev_knw_recog', 'Child dev. knowledge'),
        ('practices_24', 'Activities, past 24h'), ('confidence', 'Parenting confidence')]

f = Fig(grid=1.2)
LX, WX = 290, 420          # outcome labels end at LX; wave labels end at WX - 12; bars start at WX
BX1 = 900
BW = BX1 - WX
bh, inner, grp, top = 34, 6, 106, 26
f.text(BX1, top - 6, 'at the maximum', size='tick', weight='emph', anchor='end')
f.text(WX, top - 6, 'below it', size='tick', color=T.mut)
for i, (o, lab) in enumerate(ROWS):
    y0 = top + 8 + i * grp
    f.text(LX, y0 + bh + inner / 2 + 9, lab, size='label', anchor='end')
    for w, wl in ((0, 'baseline'), (1, 'endline')):
        y = y0 + w * (bh + inner)
        f.text(WX - 12, y + bh / 2 + 8, wl, size='tick', color=T.mut, anchor='end')
        segs = sorted(DIST[(o, w)])
        vmax = segs[-1][0]
        below = [s for s in segs if s[0] < vmax - 1e-9]
        x = WX
        for k, (_, sh) in enumerate(below):
            c = T.ramp_at(T.seq_ink[:3], k / max(1, len(below) - 1)) if len(below) > 1 else T.seq_ink[1]
            f.rect(x, y, sh * BW, bh, fill=c)
            f.line(x + sh * BW, y, x + sh * BW, y + bh, color=T.bg, sw=2)   # knock-out separator
            x += sh * BW
        top_share = segs[-1][1]
        f.rect(x, y, BX1 - x, bh, fill=T.ink)
        f.text(BX1 - 10, y + bh / 2 + 9, f'{top_share * 100:.0f}%', size='label', weight='emph',
               color=T.bg, anchor='end')
f.text(10, top + 8 + 4 * grp + 4, '* parents of 0–2-year-olds only', size='floor', color=T.mut)
f.save('s43-the-ceiling-problem')
