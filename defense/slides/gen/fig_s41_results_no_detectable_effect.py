"""Slide 41 · Results: no detectable effect (card b5 · B5-A · forest plot, eight outcomes, ITT).
Data: defense/data/bebbo/itt_tot.csv (Pooled, ITT rows), made by data/bebbo/itt_tot.py, which re-estimates the
thesis tables "Pooled: OLS - Endline - {Knowledge and Awareness, Confidence and Attitudes, Practices}" and matches
every coefficient, SE, N and FDR-adjusted p. Axis = SD of the endline - baseline change (est_sdchg, 95% CI).
Same grammar as slides 26 / 30 (forest + a small regression table + a model footer): forest in SD of change; columns =
ITT in natural units (SE), raw p, FDR p (BH across the 8), control-group baseline mean with its scale, N; footer = model,
controls, SE type. No stars: the thesis Bebbo tables star on the FDR p, and none is below 0.10.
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
SCALE = {'health_knw': '0–1', 'dev_knw_recog': '0–1', 'confidence': '1–4', 'attitude': '1–4',
         'was_breastfed': '0–1', 'practices_24': '0–6', 'practices_agree': '1–4', 'practices_hostility': '1–4'}
DOM = ['Knowledge and awareness', 'Confidence and attitudes', 'Practices']

LX = 22                        # row labels, left-aligned
PX0, PX1, LO, HI = 262, 512, -0.30, 0.30
X = Fig.scale(LO, HI, PX0, PX1)
CE, CP, CF, CM, CN = 600, 694, 764, 836, 940     # column centres (N: right edge)
top, rh, sh = 52, 32, 20                          # first section top, row height, section-head height


def sgn(v, d=3):
    return ('−' if v < 0 else '+') + f'{abs(v):.{d}f}'


# column heads
hy = 22
f.text((PX0 + PX1) / 2, hy, 'ITT effect, SD of the change', size='tick', color=T.mut, anchor='mid')
f.text((PX0 + PX1) / 2, hy + 20, '(95% CI)', size='floor', color=T.mut, anchor='mid')
for x, a, b in ((CE, 'Effect', '(SE)'), (CP, 'p', ''), (CF, 'FDR p', ''), (CM, 'Control', 'baseline mean'),
                (CN - 18, 'N', '')):
    f.text(x, hy, a, size='tick', weight='emph' if a == 'FDR p' else 'normal', anchor='mid')
    if b:
        f.text(x, hy + 20, b, size='floor', color=T.mut, anchor='mid')

ys = []
y = top
for gi, g in enumerate(GROUPS):
    if gi:
        f.line(LX, y - 6, 940, y - 6, color=T.rule, sw=HAIR)
    f.text(LX, y + 14, DOM[gi], size='floor', color=T.mut)
    y += sh
    for o in g:
        ys.append((o, y + rh / 2)); y += rh
    y += 8
ybot = y - 8

# axis: gridlines at the ticks, zero line
g0 = top
for v in (-0.2, -0.1, 0.1, 0.2):
    f.line(X(v), g0, X(v), ybot, color=T.rule, sw=HAIR)
f.line(X(0), g0, X(0), ybot, color=T.mut, sw=2)
for v in (-0.2, 0, 0.2):
    f.text(X(v), ybot + 20, ('−' if v < 0 else '+' if v > 0 else '') + f'{abs(v):.1f}'.replace('0.0', '0'),
           size='tick', color=T.mut, anchor='mid')

for o, yy in ys:
    r = {k: float(v) for k, v in R[o].items() if k not in ('sample', 'outcome', 'domain', 'model')}
    f.text(LX, yy + 7, LAB[o], size='label', weight='emph')
    f.line(X(max(r['lo95_sdchg'], LO)), yy, X(min(r['hi95_sdchg'], HI)), yy, color=T.ink, sw=3)
    f.circle(X(r['est_sdchg']), yy, 7, fill=T.ink)
    f.text(CE, yy + 7, f'{sgn(r["est"])} ({r["se"]:.3f})', size='tick', anchor='mid')
    sig = r['p_raw'] < 0.05
    f.text(CP, yy + 7, f'{r["p_raw"]:.3f}', size='tick', anchor='mid',
           weight='emph' if sig else 'normal', color=T.ink if sig else T.mut)
    f.text(CF, yy + 7, f'{r["p_bh"]:.3f}', size='tick', weight='emph', anchor='mid')
    f.text(CM, yy + 7, f'{r["control_mean_baseline"]:.2f}', size='tick', anchor='end' if False else 'mid')
    f.text(CM + 28, yy + 7, SCALE[o], size='floor', color=T.mut)
    f.text(CN, yy + 7, house.fmt(r["n"]), size="tick", color=T.mut, anchor="end")

fy = ybot + 46
f.text(LX, fy, 'ITT · OLS on the endline − baseline change · controls: parent gender, education, language, relationship '
       'to child, child age, number of children, parent age, urban, country · classical SEs', size='floor', color=T.mut)
f.text(LX, fy + 18, 'Effect in each outcome’s own units · FDR p: Benjamini–Hochberg across the 8 outcomes · '
       '* parents of 0–2-year-olds only (no child-age control)', size='floor', color=T.mut)
f.save('s41-results-no-detectable-effect')
