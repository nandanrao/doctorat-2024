"""Slide 13 · What a respondent costs, 44 studies (card f8 · D), redesigned for the full canvas.
Data: data/derived/vlab_ad_cost.json (derive/vlab_ad_cost.py, from vlab.digital scripts/data/ad-cost.json; CLAIMS.md C-091, VERIFIED, read-only
production DB, as of 2026-08-25): advertising cost per newly recruited respondent, one value per study,
44 studies with 200+ new respondents. Only percentiles, min and max are stored (no per-study values), so this is a
box drawn from them. US validation study: $6.30 of advertising per participant (thesis ch. 1, C-014).
Advertising only: vlab.digital's rule is that this is never presented as a price."""
import house
from house import Fig, T

A = house.load_json('derived/vlab_ad_cost.json', 'vlab_ad_cost.py')
p, lo, hi, n = A['percentiles'], A['min'], A['max'], A['n_studies']
US = house.load_yaml('thesis/ch1_comparison.yaml')['us_ad_cost']['mean']

f = Fig(h=430, grid=1.2)
x0, x1 = 30, 930
X = Fig.scale(0, 9, x0, x1)
yt, ya = 100, 230                         # top of the grid lines, axis
yc, bh = 170, 40                          # box centre and height
for v in range(10):
    f.line(X(v), yt, X(v), ya, color=T.rule, sw=1)
    f.text(X(v), ya + 26, f'${v}', size='tick', color=T.mut, anchor='mid')
# min-max hairline, p10-p90 whisker, IQR box, median
f.line(X(lo), yc, X(hi), yc, color=T.neu, sw=1.5)
f.line(X(p['p10']), yc, X(p['p90']), yc, color=T.ink, sw=2.5)
for v in (p['p10'], p['p90']):
    f.line(X(v), yc - 10, X(v), yc + 10, color=T.ink, sw=2.5)
f.rect(X(p['p25']), yc - bh / 2, X(p['p75']) - X(p['p25']), bh, fill=T.neu_tint, stroke=T.ink, sw=1.5)
f.line(X(p['median']), yc - bh / 2 - 8, X(p['median']), yc + bh / 2 + 8, color=T.ink, sw=3.5)
f.text(X(p['median']), yc - bh / 2 - 18, f'median ${p["median"]:.2f}', size='label', weight='bold', anchor='mid')
f.text(X(p['median']), yc + bh / 2 + 30, f'middle half ${p["p25"]:.2f}–{p["p75"]:.2f}', size='tick',
       color=T.mut, anchor='mid')
f.text(X(p['p90']) + 10, yc - 10, f'9 in 10 under ${p["p90"]:.2f}', size='tick', color=T.mut)
f.text(X(hi), yc - 10, f'max ${hi:.2f}', size='tick', color=T.mut, anchor='end')
# our US study
f.line(X(US), yt, X(US), ya, color=T.ink, sw=3)
f.text(X(US) - 10, yt + 22, f'our US study ${US:.2f}', size='tick', weight='emph', anchor='end')
f.text(X(US) - 10, yt + 44, '72 cells, US market', size='tick', color=T.mut, anchor='end')
f.text(0, ya + 72, f'Ad cost per newly recruited respondent, {n} studies with 200+ new respondents each.',
       size='floor', color=T.mut)
f.text(0, ya + 92, 'Advertising only: no incentives, no fees. Virtual Lab production database, Aug 2026.',
       size='floor', color=T.mut)
f.save('s13-what-a-respondent-costs-44-studies')
