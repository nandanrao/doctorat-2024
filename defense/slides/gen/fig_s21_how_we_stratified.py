"""Slide 21 · How we stratified (card mr3 · A · two ad sets, one question, one loop). Schematic.

Left: a district's circles carry a broad ad set and, where non-solid respondents fell short, a lookalike ad set.
Middle: the chatbot's dwelling question. Right: the respondent's answer sets the stratum (non-solid quota 30%,
solid/semi-solid 70%). Loop: the Ch1 loop (price per respondent in each stratum -> budget moves).
Colour: lookalike and non-solid = the low-SES side (T.tgt); everything else ink/grey.

Source: vlab-research/campaigns/mnm-one-shot-make-strata.ipynb (cross-section recruitment: per-district stratum,
age_min 20, base quota int(quota * 0.7) for solid/semi-solid, rest for dwelling == non-solid; audience
vlab-mnm-kutcha-lookalike built from non-solid respondents). Lookalike only in districts below the 30% non-solid
share in scoping (monitor.ipynb rule; cities.csv include_audience). NOTE: the feed-experiment recruitment
(mnm-ind-effect-make-strata.ipynb) used different strata (gender x age x arm x dwelling, equal quotas), so the
70/30 split is the cross-section design; the panel's configuration was not checked.
"""
from house import Fig, T

f = Fig(grid=1.2)


def box(x, y, w, h, stroke=T.ink, fill=None, sw=2):
    f.rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=10)


# ---------------------------------------------------------------- left: ad sets in one district
LX, LW = 20, 290
f.text(LX, 34, 'In each district', size='tick', color=T.mut)
box(LX, 52, LW, 104)
f.text(LX + 18, 92, 'Broad ad set', size='label', weight='emph')
f.text(LX + 18, 126, 'everyone 20+ in the circles', size='tick')
box(LX, 176, LW, 136, stroke=T.tgt, sw=3)
f.text(LX + 18, 216, 'Lookalike ad set', size='label', weight='emph', color=T.tgt)
f.text(LX + 18, 250, 'like our non-solid', size='tick')
f.text(LX + 18, 278, 'respondents; only where', size='tick')
f.text(LX + 18, 302, 'they fell short', size='tick')

# ---------------------------------------------------------------- middle: the question
MX, MW = 380, 240
BXk = LX + LW + 16
f.path(f'M{LX + LW + 4},104 L{BXk},104 L{BXk},244 L{LX + LW + 4},244', stroke=T.ink, sw=2)
f.arrow(BXk, 182, MX - 8, 182, color=T.ink)
box(MX, 120, MW, 124, fill=T.neu_tint, stroke=None)
f.text(MX + MW / 2, 158, 'Chatbot asks:', size='tick', color=T.mut, anchor='mid')
f.text(MX + MW / 2, 192, 'What is your', size='label', anchor='mid')
f.text(MX + MW / 2, 224, 'house made of?', size='label', anchor='mid')

# ---------------------------------------------------------------- right: strata
RX, RW = 690, 250
f.arrow(MX + MW + 8, 160, RX - 8, 104, color=T.ink)
f.arrow(MX + MW + 8, 204, RX - 8, 262, color=T.ink)
box(RX, 52, RW, 104)
f.text(RX + 18, 92, 'Solid / semi', size='label', weight='emph')
f.text(RX + 18, 126, 'quota 70%', size='tick')
box(RX, 210, RW, 104, stroke=T.tgt, sw=3)
f.text(RX + 18, 250, 'Non-solid', size='label', weight='emph', color=T.tgt)
f.text(RX + 18, 284, 'quota 30%', size='tick')
f.text(MX + MW / 2, 280, 'the answer, not the', size='tick', color=T.mut, anchor='mid')
f.text(MX + MW / 2, 306, 'ad set, sets the stratum', size='tick', color=T.mut, anchor='mid')

# ---------------------------------------------------------------- the loop back
y = 372
f.path(f'M{RX + RW / 2:.0f},314 L{RX + RW / 2:.0f},{y} L{LX + LW / 2:.0f},{y}', stroke=T.ink, sw=2.5,
       extra='stroke-dasharray="7 5"')
f.arrow(LX + LW / 2, y, LX + LW / 2, 320, color=T.ink)
f.text(480, y - 12, 'price per respondent, per stratum → move budget', size='tick', anchor='mid', extra=f'paint-order="stroke" stroke="{T.bg}" stroke-width="8"')
f.text(480, y + 34, 'the Ch1 loop', size='label', weight='emph', anchor='mid')
f.text(LX, 447, 'quotas per district, cross-section recruitment', size='floor', color=T.mut)
f.tag_schematic()
f.save('s21-how-we-stratified')
