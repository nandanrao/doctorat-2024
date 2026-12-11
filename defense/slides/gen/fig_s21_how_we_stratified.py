"""Slide 21 · How we stratified (two ad sets, one question, one loop). Schematic.

Left: each district gets a broad ad set and, where non-solid respondents fell short, a lookalike ad set built from
earlier non-solid respondents. Middle: the chatbot's dwelling question; the answer, not the ad set, sets the
stratum. Right: two strata per district, solid/semi-solid 70% and non-solid 30% of the district's sample; a full
stratum stops recruiting. Loop: cost per respondent in each stratum -> budget to the strata still short (the
Chapter 2 loop). Colour: lookalike and non-solid = the low-SES side (T.tgt); everything else ink/grey.
All text is centred in its box (CAP/PITCH block centring, as in s01).

Sources. Mechanism: project Baseline Note, "Dynamic Recruitment Optimization" (one ad set per district, daily budget
per district, Lookalike Audiences from previous respondents applied where a subgroup is under-represented,
over-represented subgroups excluded). Thesis (02-malaria body.tex l. 152, 206): recruitment stratified by district
and dwelling type, more budget toward the more vulnerable dwellings, composition monitored in real time.
70/30: vlab-research/campaigns/mnm-one-shot-make-strata.ipynb (cross-section: base quota int(quota * 0.7) for
solid/semi-solid, rest for non-solid; audience vlab-mnm-kutcha-lookalike). Not in the thesis: flagged in the notes.
"""
from house import Fig, T, SIZES

f = Fig(grid=1.2)
CAP = 0.70                   # IBM Plex Sans cap height, in em
P1, P2 = 30, 25              # title -> first line, line -> line (baseline to baseline)


def em(size):
    return SIZES[size] / f.k


def box(cx, y, w, h, title, lines=(), color=T.ink, stroke=T.ink, fill=None, sw=2, title_size='label'):
    """Title plus lines, centred as one block (title cap height to last baseline) in the box."""
    if stroke or fill:
        f.rect(cx - w / 2, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=10)
    block = CAP * em(title_size) + (P1 + P2 * (len(lines) - 1) if lines else 0)
    b = y + (h - block) / 2 + CAP * em(title_size)
    f.text(cx, b, title, size=title_size, weight='emph', color=color, anchor='mid')
    for i, s in enumerate(lines):
        f.text(cx, b + P1 + P2 * i, s, size='tick', anchor='mid')


# ---------------------------------------------------------------- left: ad sets in one district
LC, LW = 165, 290
f.text(LC, 30, 'Ads, in each district', size='tick', color=T.mut, anchor='mid')
box(LC, 48, LW, 96, 'Broad ad set', ['everyone in the district’s circles'])
box(LC, 168, LW, 140, 'Lookalike ad set', ['people like our non-solid', 'respondents, added where', 'they fell short'],
    color=T.tgt, stroke=T.tgt, sw=3)

# ---------------------------------------------------------------- middle: the question
MC, MW = 500, 230
f.text(MC, 30, 'Chatbot', size='tick', color=T.mut, anchor='mid')
XJ = LC + LW / 2 + 18
f.path(f'M{LC + LW / 2 + 4},96 L{XJ},96 L{XJ},238 L{LC + LW / 2 + 4},238', stroke=T.ink, sw=2)
f.arrow(XJ, 170, MC - MW / 2 - 8, 170, color=T.ink)
f.rect(MC - MW / 2, 116, MW, 108, fill=T.neu_tint, rx=10)
b = 116 + (108 - (CAP * em('label') + 30)) / 2 + CAP * em('label')       # two label lines, centred as a block
f.text(MC, b, 'What is your', size='label', anchor='mid')
f.text(MC, b + 30, 'house made of?', size='label', anchor='mid')
f.text(MC, 258, 'the answer, not the ad,', size='tick', color=T.mut, anchor='mid')
f.text(MC, 283, 'sets the stratum', size='tick', color=T.mut, anchor='mid')

# ---------------------------------------------------------------- right: strata
RC, RW = 815, 250
f.text(RC, 30, 'Stratum, in each district', size='tick', color=T.mut, anchor='mid')
f.arrow(MC + MW / 2 + 8, 150, RC - RW / 2 - 8, 96, color=T.ink)
f.arrow(MC + MW / 2 + 8, 192, RC - RW / 2 - 8, 238, color=T.ink)
box(RC, 48, RW, 96, 'Solid or semi-solid', ['70% of the sample'])
box(RC, 190, RW, 96, 'Non-solid', ['30% of the sample'], color=T.tgt, stroke=T.tgt, sw=3)
f.text(RC, 316, 'a full stratum stops recruiting', size='tick', color=T.mut, anchor='mid')

# ---------------------------------------------------------------- the loop back
y = 378
f.path(f'M{RC:.0f},330 L{RC:.0f},{y} L{LC:.0f},{y}', stroke=T.ink, sw=2.5, extra='stroke-dasharray="7 5"')
f.arrow(LC, y, LC, 316, color=T.ink)
f.text(490, y - 12, 'every round: cost per respondent in each stratum → budget to what is short', size='tick',
       anchor='mid', extra=f'paint-order="stroke" stroke="{T.bg}" stroke-width="8"')
f.text(490, y + 34, 'the same loop as Chapter 2', size='label', weight='emph', anchor='mid')
f.tag_schematic()
f.save('s21-how-we-stratified')
