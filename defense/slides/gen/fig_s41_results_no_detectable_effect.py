"""Slide 41 · Results: no detectable effect (card b5 · B5-A · forest plot, eight outcomes, ITT).
Data: defense/data/bebbo/itt_tot.csv (Pooled, ITT rows), made by data/bebbo/itt_tot.py, which re-estimates the
thesis tables "Pooled: OLS - Endline - {Knowledge and Awareness, Confidence and Attitudes, Practices}" and matches
every coefficient, SE, N and FDR-adjusted p. Axis = SD of the endline - baseline change (est_sdchg, 95% CI).
Kept on the canvas: estimate + CI, raw p, FDR p. Moved to notes / the table click: natural units, control mean, N.
All rows ink: no SES / platform meaning here.
Every outcome is scored so higher = better (bebbo code/functions.R likert_col puts the 'Correct' end at 4), hence
"Rejects phys. punishment" and "Non-hostile practices": a positive effect means less support / less hostility."""
import house
from house import Fig, T, HAIR

R = {r['outcome']: r for r in house.read_csv('bebbo/itt_tot.csv', 'bebbo/itt_tot.py')
     if r['sample'] == 'Pooled' and r['model'] == 'ITT'}
GROUPS = [['health_knw', 'dev_knw_recog'], ['confidence', 'attitude'],
          ['was_breastfed', 'practices_24', 'practices_agree', 'practices_hostility']]
LAB = {'health_knw': 'Vaccine knowledge*', 'dev_knw_recog': 'Child dev. knowledge',
       'confidence': 'Parenting confidence', 'attitude': 'Rejects phys. punishment',
       'was_breastfed': 'Breastfed*', 'practices_24': 'Activities, past 24h',
       'practices_agree': 'Positive practices', 'practices_hostility': 'Non-hostile practices'}

f = Fig(grid=1.2)
LX = 372                       # right edge of the row labels
PX0, PX1, LO, HI = 392, 712, -0.30, 0.30
X = Fig.scale(LO, HI, PX0, PX1)
CP, CF = 800, 912              # centres of the p and FDR p columns
top, rh, gap = 40, 40, 16

# column heads
f.text((PX0 + PX1) / 2, top - 14, 'effect, SD of change', size='tick', color=T.mut, anchor='mid')
f.text(CP, top - 14, 'p', size='tick', color=T.mut, anchor='mid')
f.text(CF, top - 14, 'FDR p', size='tick', weight='emph', anchor='mid')

ys = []
y = top + rh / 2
for gi, g in enumerate(GROUPS):
    for o in g:
        ys.append((o, y)); y += rh
    if gi < len(GROUPS) - 1:
        f.line(24, y - rh / 2 + gap / 2, 936, y - rh / 2 + gap / 2, color=T.rule, sw=HAIR)
        y += gap
ybot = y - rh / 2

# axis: gridlines at the ticks, zero line
for v in (-0.2, -0.1, 0.1, 0.2):
    f.line(X(v), top, X(v), ybot, color=T.rule, sw=HAIR)
f.line(X(0), top, X(0), ybot, color=T.mut, sw=2)
for v in (-0.2, 0, 0.2):
    f.text(X(v), ybot + 26, ('−' if v < 0 else '+' if v > 0 else '') + f'{abs(v):.1f}'.replace('0.0', '0'),
           size='tick', color=T.mut, anchor='mid')

for o, yy in ys:
    r = {k: float(v) for k, v in R[o].items() if k not in ('sample', 'outcome', 'domain', 'model')}
    f.text(LX, yy + 9, LAB[o], size='label', anchor='end')
    f.line(X(max(r['lo95_sdchg'], LO)), yy, X(min(r['hi95_sdchg'], HI)), yy, color=T.ink, sw=3)
    f.circle(X(r['est_sdchg']), yy, 7, fill=T.ink)
    sig = r['p_raw'] < 0.05
    f.text(CP, yy + 9, f'{r["p_raw"]:.3f}', size='label', anchor='mid',
           weight='emph' if sig else 'normal', color=T.ink if sig else T.mut)
    f.text(CF, yy + 9, f'{r["p_bh"]:.3f}', size='label', weight='emph', anchor='mid')

f.text(24, 452, '* parents of 0–2-year-olds only (N ≈ 700; others N ≈ 1,900–2,000)', size='floor', color=T.mut)
f.save('s41-results-no-detectable-effect')
