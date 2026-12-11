"""Slide 8 · US design: 72 cells, real prices (card f4 · A2, the heat map).
Data: ~/Documents/survey-sampling-with-ads/us-production/data/derived/cell_costs.csv: realized ad cost per respondent
per cell = ad spend / raw respondents, both US waves pooled ($9,120 over 1,534; before the cleaning to 1,447).
Colour: T.chp_ramp, interpolated in OKLab on a log-price scale. Price is a quantity, so a sequential ramp; the
terracotta ramp rather than T.seq_ink because tokens.py reserves it for prices and costs (T.seq = chp_ramp) and the
price p is terracotta in the slides before (s04-s06), so darker = pricier reads as "more p".
Outlined cells: cheapest and priciest."""
import csv, math, os
from house import Fig, T

D = os.path.expanduser('~/Documents/survey-sampling-with-ads/us-production/data/derived/cell_costs.csv')
P = {}
for r in csv.DictReader(open(D)):
    P[(r['gender'], r['age'], r['education'], r['location'])] = float(r['ad_spend_usd']) / int(r['respondents_raw'])
LO, HI = math.log(0.9), math.log(20)


def t(p):
    return min(1, max(0, (math.log(p) - LO) / (HI - LO)))


def col(p):
    return T.ramp_at(T.chp_ramp, t(p))


AGES = ['18-29', '30-44', '45-64', '65+']
EDUS = [('low', 'low edu'), ('medium', 'mid edu'), ('high', 'high edu')]
LOCS = ['urban', 'suburban', 'rural']
mn, mx = min(P, key=P.get), max(P, key=P.get)

f = Fig(grid=1.2)
CW, CH, G, EG, GG = 41, 54, 3, 14, 34
X0, Y0 = 84, 92
EW = 3 * CW + 2 * G                       # one education group
BW = 3 * EW + 2 * EG                      # one gender block
for gi, (g, glab) in enumerate((('men', 'Men'), ('women', 'Women'))):
    bx = X0 + gi * (BW + GG)
    f.text(bx + BW / 2, 26, glab, size='label', weight='emph', anchor='mid')
    for e, (ed, elab) in enumerate(EDUS):
        ex = bx + e * (EW + EG)
        f.text(ex + EW / 2, 62, elab, size='tick', color=T.mut, anchor='mid')
        for k, l in enumerate(LOCS):
            x = ex + k * (CW + G)
            f.text(x + CW / 2, Y0 + 4 * (CH + G) + 18, l[0].upper(), size='floor', color=T.mut, anchor='mid')
            for a, ag in enumerate(AGES):
                y = Y0 + a * (CH + G)
                key = (g, ag, ed, l); p = P[key]
                ext = key in (mn, mx)
                f.rect(x, y, CW, CH, fill=col(p), stroke=T.ink if ext else None, sw=4 if ext else 0)
                f.text(x + CW / 2, y + CH / 2 + 8, f'{p:.0f}', size='tick',
                       color=T.white if t(p) > .5 else T.ink, anchor='mid')
for a, ag in enumerate(AGES):
    f.text(X0 - 12, Y0 + a * (CH + G) + CH / 2 + 8, ag.replace('-', '–'), size='tick', anchor='end')

# legend: ramp + the spread
ly = 400
f.text(0, ly + 16, '$ per respondent', size='tick', color=T.mut)
lx, lw = 180, 260
for i in range(52):
    f.rect(lx + i * lw / 52, ly, lw / 52 + .6, 18, fill=T.ramp_at(T.chp_ramp, i / 51))
for v in (1, 2, 5, 10, 20):
    f.text(lx + lw * t(v), ly + 44, f'${v}', size='tick', color=T.mut, anchor='mid')
f.text(960, ly + 16, f'${P[mn]:.2f} to ${P[mx]:.2f}: a {P[mx] / P[mn]:.0f}× spread', size='label',
       weight='emph', anchor='end')
f.text(960, ly + 44, 'U / S / R = urban / suburban / rural', size='floor', color=T.mut, anchor='end')
f.save('s08-us-design-72-cells-real-prices')
