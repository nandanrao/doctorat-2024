"""Slide 9 · How close did we get? The same 72-cell grid as slide 8 (gen/ch1grid.py, cell for cell), so the two
slides flip back and forth: slide 8 colours each cell by its price, this one by how far the respondents we got
are from the ideal number given that price.
Data: data/derived/ch1_optimum_vs_actual.csv (derive/ch1_cells.py, from us-production optimum_vs_actual.py),
rows with price_incl_incentive = True (ad cost + $5 incentive, as the optimizer priced it). Ideal = cost-aware
closed form n* proportional to W / sqrt(p) (equal sigma), same budget. Each cell: ideal (top), got (middle,
bold), got - ideal (bottom). Colour: |got - ideal| in respondents on T.tgt_ramp (slate: the targeting check, as
on slide 10); darker = further off. The ideal is rounded to a whole respondent and the difference is computed
from the rounded ideal, so the three printed numbers add up."""
import house
from house import Fig, T
from ch1grid import CW, CH, grid

D = {}
for r in house.read_csv('derived/ch1_optimum_vs_actual.csv', 'ch1_cells.py'):
    if r['price_incl_incentive'] != 'True':
        continue
    c = dict(kv.split(':') for kv in r['cell'].split(','))
    D[(c['gender'], c['age'], c['education'], c['location'])] = (round(float(r['n_optimum'])), int(r['n_actual']))
assert len(D) == 72
TOP = 8                                    # respondents off at the darkest end of the ramp


def t(d):
    return min(1, abs(d) / TOP)


def col(d):
    return T.ramp_at(T.tgt_ramp, t(d))


def sign(d):
    return f'+{d}' if d > 0 else (f'−{-d}' if d < 0 else '0')


f = Fig(grid=1.2)


def cell(x, y, key):
    ideal, got = D[key]
    d = got - ideal
    f.rect(x, y, CW, CH, fill=col(d))
    dark = t(d) > .5
    f.text(x + CW / 2, y + 16, str(ideal), size='floor', color=T.white if dark else T.ink, anchor='mid')
    f.text(x + CW / 2, y + 32, str(got), size='floor', weight='emph', color=T.white if dark else T.ink, anchor='mid')
    f.text(x + CW / 2, y + 48, sign(d), size='floor', color=T.white if dark else T.ink, anchor='mid')


grid(f, cell)

# legend: ramp (same place as slide 8's price ramp) and a key to the three numbers
ly = 400
f.text(0, ly + 16, 'got − ideal', size='tick', color=T.mut)
lx, lw = 180, 260
for i in range(52):
    f.rect(lx + i * lw / 52, ly, lw / 52 + .6, 18, fill=T.ramp_at(T.tgt_ramp, i / 51))
for v in (0, 2, 4, 6, 8):
    f.text(lx + lw * v / TOP, ly + 44, str(v) if v < TOP else f'{v}+', size='tick', color=T.mut, anchor='mid')
f.text(lx + lw + 14, ly + 16, 'respondents off', size='tick', color=T.mut)
within = sum(abs(g - i) <= 5 for i, g in D.values())
f.text(960, ly + 16, f'{within} of 72 cells within 5 respondents of the ideal', size='label', weight='emph',
       anchor='end')
f.text(960, ly + 44, 'in each cell: ideal given price · got · got − ideal', size='floor', color=T.mut, anchor='end')
f.save('s09-how-close-did-we-get')
