"""Slide 20 · Dwelling type as a risk proxy (one question, three answers, and what they predict).

Left: the chatbot question and its three answers (quick-reply chips), coloured as the bars on the right.
Right: share of households with malaria in the last 2 weeks, by dwelling type, within three groups of districts
(top quarter / middle half / bottom quarter of district malaria incidence). Scoping survey, Jul-Aug 2020, i.e.
before any stratification: this is why we stratified, not what it produced.
Colour: non-solid (the group we then over-sampled) = T.tgt, semi-solid = a lighter step of the same ramp,
solid = T.neu.

Data: data/thesis/scoping_dwelling.yaml, read off the Baseline Note's "Malaria incidence and dwelling type"
chart (2-week incidence). NOT in the thesis: the thesis has only pairwise correlations (malaria_correlates.tex)
and the sentence that solid homes had lower incidence (body.tex l. 152). Flagged in the speaker notes only.
"""
import house
from house import Fig, T

D = house.load_yaml('thesis/scoping_dwelling.yaml')
V = D['week2_pct']

COL = {'non_solid': T.tgt, 'semi_solid': T.tgt_ramp[2], 'solid': T.neu}
TXT = {'non_solid': T.bg, 'semi_solid': T.ink, 'solid': T.bg}
LAB = {'non_solid': 'Non-solid', 'semi_solid': 'Semi-solid', 'solid': 'Solid'}

f = Fig(grid=1.2)
# ---------------------------------------------------------------- the question
BX, BY = 30, 40
f.circle(BX + 20, BY + 30, 18, fill=T.neu_tint)
f.rect(BX + 50, BY, 330, 58, fill=T.neu_tint, rx=29)
f.text(BX + 72, BY + 38, 'What is your house made of?', size='label')
y = BY + 84
for k in ('non_solid', 'semi_solid', 'solid'):
    w = len(LAB[k]) * 12.6 + 34
    f.rect(BX + 50, y, w, 44, fill=COL[k], rx=22)
    f.text(BX + 50 + w / 2, y + 30, LAB[k], size='tick', color=TXT[k], anchor='mid', weight='emph')
    y += 56
f.text(BX + 50, y + 22, 'non-solid: mud, tin or straw', size='floor', color=T.mut)
f.text(BX, 447, 'Scoping survey, Jul–Aug 2020, before we stratified', size='floor', color=T.mut)

# ---------------------------------------------------------------- what the answer predicts
RX = 470
f.line(RX - 40, 30, RX - 40, 440, color=T.rule, sw=1.5)
f.text(RX, 40, 'Household had malaria in the last 2 weeks', size='label', weight='emph')
SX = 340 / 5.0               # px per percentage point
BH, BG = 24, 5
groups = [('upper', 'Districts with the most malaria (top quarter)'),
          ('inter', 'Middle half of districts'),
          ('lower', 'Districts with the least malaria (bottom quarter)')]
y = 76
for g, head in groups:
    f.text(RX, y + 14, head, size='tick', color=T.mut)
    y += 26
    y0 = y
    for k in ('non_solid', 'semi_solid', 'solid'):
        v = V[g][k]
        f.rect(RX, y, max(v * SX, 1.5), BH, fill=COL[k])
        f.text(RX + v * SX + 8, y + 18, f'{v:.1f}%', size='tick',
               color=T.tgt if k == 'non_solid' else T.ink, weight='emph' if k == 'non_solid' else 'normal')
        y += BH + BG
    f.line(RX, y0 - 3, RX, y - BG + 3, color=T.ink, sw=1.5)
    y += 22
f.save('s20-dwelling-type-as-a-risk-proxy')
