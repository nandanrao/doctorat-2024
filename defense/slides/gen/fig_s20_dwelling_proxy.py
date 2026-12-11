"""Slide 20 · Dwelling type as a risk proxy (card m3 · A · one question, three answers).

Left: the chatbot question and its three answers (as quick-reply chips). Below: the pairwise correlation of each
dwelling answer with "any household member had malaria in the last 5 years". Right: the resulting sample mix.
Colour: solid = higher SES (T.chp); semi-solid and non-solid = lower SES (T.tgt). Non-solid has no bar because the
thesis table reports only the solid and semi-solid rows.

Data: thesis ch2 tables/malaria_correlates.tex, column (1): solid -0.056***, semi-solid +0.031***; N = 7,548 scoping
respondents (Jul 23 - Aug 19, 2020). "approximately 55% reside in non- or semi-solid dwellings" (both samples):
body.tex, sample description. Dwelling categories: body.tex footnote (DHS: non-solid = mud, tin, straw).
"""
import house
from house import Fig, T, fmt

C = house.load_yaml('thesis/malaria_correlates.yaml')

f = Fig(grid=1.2)
# ---------------------------------------------------------------- the question
BX, BY = 30, 22
f.circle(BX + 20, BY + 30, 18, fill=T.neu_tint)
f.rect(BX + 50, BY, 390, 58, fill=T.neu_tint, rx=29)
f.text(BX + 72, BY + 38, 'What is your house made of?', size='label')
chips = [('Solid', T.chp_tint, T.chp_dark), ('Semi-solid', T.tgt_tint, T.tgt_dark), ('Non-solid', T.tgt_tint, T.tgt_dark)]
x = BX + 50
for lab, fill, ink in chips:
    w = len(lab) * 12.6 + 34
    f.rect(x, BY + 80, w, 44, fill=fill, rx=22)
    f.text(x + w / 2, BY + 110, lab, size='tick', color=ink, anchor='mid', weight='emph')
    x += w + 14

# ---------------------------------------------------------------- correlations
f.text(BX, 232, 'Correlation with malaria in the household, last 5 years', size='tick', color=T.mut)
X0 = 410                    # zero line
sx = 2600                   # px per unit of r
rows = [('Solid', C['solid']['r'], T.chp), ('Semi-solid', C['semi_solid']['r'], T.tgt)]
for i, (lab, r, col) in enumerate(rows):
    y = 256 + i * 62
    f.text(150, y + 26, lab, size='label', anchor='end')
    x0, x1 = sorted((X0, X0 + r * sx))
    f.rect(x0, y, x1 - x0, 36, fill=col)
    s = fmt(r, 3) if r < 0 else '+' + fmt(r, 3)
    if r < 0:
        f.text(x0 - 10, y + 26, s, size='label', weight='emph', color=col, anchor='end')
    else:
        f.text(x1 + 10, y + 26, s, size='label', weight='emph', color=col)
f.line(X0, 246, X0, 384, color=T.ink, sw=2)
f.text(BX, 447, f"Scoping survey, Jul–Aug 2020, N = {fmt(C['n']['value'])}; both p < 0.01", size='floor', color=T.mut)

# ---------------------------------------------------------------- the sample
RX = 660
f.line(RX - 40, 30, RX - 40, 420, color=T.rule, sw=1.5)
f.text(RX, 200, f"≈{100 * C['share_non_or_semi_solid']['value']:.0f}%", size='big', weight='emph', color=T.tgt)
f.text(RX, 240, 'of respondents live in', size='label')
f.text(RX, 274, 'non- or semi-solid', size='label', color=T.tgt, weight='emph')
f.text(RX, 308, 'homes', size='label')
f.text(RX, 350, 'both survey samples', size='tick', color=T.mut)
f.save('s20-dwelling-type-as-a-risk-proxy')
