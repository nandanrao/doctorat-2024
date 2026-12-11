"""Slide 27a · Clinic records: what HMIS gives us, set up as the timeline the event study uses.

Top: one line on what is counted. Middle: Apr 2020 - May 2021, one cell per month for urban and for rural facilities;
Apr-Aug 2020 = before (grey), Sep 2020 on = after the campaign started (ink); the MNM campaign itself (Aug 19 2020 -
Jan 6 2021) as a thin terracotta bar above. Bottom: four numbers for the benchmark sample.
Data: data/thesis/clinic_sample.yaml (body.tex l. 217-260; tables/dd_sample.tex, benchmark columns);
campaign dates data/thesis/ch2_design.yaml.
"""
import datetime as dt
import house
from house import Fig, T

D = house.load_yaml('thesis/clinic_sample.yaml')
CD = house.load_yaml('thesis/ch2_design.yaml')['campaign']
S, M = D['subdistricts'], D['benchmark_means']

f = Fig(grid=1.2)
f.text(480, 30, 'Every month, health facilities report their malaria tests and positive cases',
       size='label', weight='emph', anchor='mid')

# ---------------------------------------------------------------- the months
X0, X1 = 250, 930
MONTHS = [(2020, m) for m in range(4, 13)] + [(2021, m) for m in range(1, 6)]
STEP = (X1 - X0) / len(MONTHS)


def mx(y, m, day=1):
    i = MONTHS.index((y, m))
    return X0 + STEP * (i + (day - 1) / 31)


# the campaign
c0, c1 = CD['start'], CD['end']
cx0, cx1 = mx(c0.year, c0.month, c0.day), mx(c1.year, c1.month, c1.day)
f.rect(cx0, 78, cx1 - cx0, 12, fill=T.chp, rx=6)
f.text(cx0, 70, 'Malaria No More campaign', size='tick', color=T.chp, weight='emph')

# before / after labels
xs = mx(2020, 9)
f.text((X0 + xs) / 2, 120, 'before', size='tick', color=T.mut, anchor='mid')
f.text((xs + X1) / 2, 120, 'after the campaign started', size='tick', anchor='mid')
f.line(xs - 4, 104, xs - 4, 262, color=T.ink, sw=1.5, dash='5 4')

# one row of month cells per facility type
ROWS = [('Urban facilities', f"{S['benchmark_urban']} subdistricts", 140),
        ('Rural facilities', f"{S['benchmark_rural']} subdistricts", 200)]
for lab, sub, y in ROWS:
    f.text(20, y + 20, lab, size='label', weight='emph')
    f.text(20, y + 44, sub, size='tick', color=T.mut)
    for i, (yy, m) in enumerate(MONTHS):
        x = X0 + STEP * i
        f.rect(x + 4, y, STEP - 8, 40, fill=T.neu_tint if (yy, m) < (2020, 9) else T.ink, rx=4)
# month labels
for i, (yy, m) in enumerate(MONTHS):
    x = X0 + STEP * (i + 0.5)
    f.text(x, 280, dt.date(yy, m, 1).strftime('%b')[0], size='tick', color=T.mut, anchor='mid')
    if m == 1 or i == 0:
        f.text(x, 302, str(yy), size='tick', color=T.mut, anchor='mid')

# ---------------------------------------------------------------- the numbers (benchmark sample)
f.line(20, 330, 940, 330, color=T.rule, sw=1.5)
stats = [(str(S['benchmark']), 'subdistricts'),
         (str(D['period']['months']), 'months'),
         (f"≈{M['cases_per_m']['all']:.0f}", 'cases per million a month'),
         (f"{M['positivity_pct']['all']:.1f}%", 'of tests positive')]
for k, (num, lab) in enumerate(stats):
    x = 20 + k * 235
    f.text(x, 382, num, size='big', weight='emph')
    f.text(x, 410, lab, size='tick', color=T.mut)
f.text(20, 452, 'Subdistricts with at least half their population inside our circles · HMIS, Ministry of Health and '
       'Family Welfare', size='floor', color=T.mut)
f.save('s27a-clinic-records')
