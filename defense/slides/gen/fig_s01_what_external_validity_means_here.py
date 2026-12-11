"""Slide 1 · What external validity means here (card o2 · A · Decomposition tree with sources).
Conceptual diagram, no data. Source: thesis 00-introduction.tex §Defining External Validity ¶1:
Campbell & Stanley (1963) split external validity into populations / settings / treatments / measures;
representativity = population (Neyman 1934); ecological validity = the other three = Schmuckler's (2001)
setting / stimulus / response. Schmuckler's three sit directly under the three C&S dimensions they match."""
from house import Fig, T, SIZES

f = Fig(grid=1.2)
HX = [150, 425, 630, 835]                     # column centres: populations | settings | treatments | measures


CAP = 0.70                                    # IBM Plex Sans cap height, in em
PITCH = 28                                    # baseline to baseline, title -> source line


def em(size):
    """Font size in drawing units."""
    return SIZES[size] / f.k


def box(cx, y, w, h, title, sub, fill=T.bg, stroke=T.ink, sw=2.5):
    """Two lines, centred as a block: from the title's cap height to the source line's baseline."""
    f.rect(cx - w / 2, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=8)
    top = y + (h - (CAP * em('label') + PITCH)) / 2
    f.text(cx, top + CAP * em('label'), title, size='label', weight='emph', anchor='mid')
    f.text(cx, top + CAP * em('label') + PITCH, sub, size='tick', color=T.mut, anchor='mid')


def chip(cx, y, w, h, label):
    """One lowercase line: centre the x-height band (with half the ascender) on the chip."""
    f.rect(cx - w / 2, y, w, h, fill=T.neu_tint, rx=h / 2)
    f.text(cx, y + h / 2 + 0.31 * em('tick'), label, size='tick', anchor='mid')


def elbow(x1, y1, x2, y2, ymid):
    f.polyline([(x1, y1), (x1, ymid), (x2, ymid), (x2, y2)], color=T.neu, sw=2)


# root
RY, RH = 4, 74
box(490, RY, 400, RH, 'External validity', 'Campbell & Stanley (1963)')

# Campbell & Stanley's four dimensions (grey chips)
CY, CH = 116, 40
for x, lab in zip(HX, ['populations', 'settings', 'treatments', 'measures']):
    elbow(490, RY + RH, x, CY, 97)
    chip(x, CY, 170, CH, lab)

# the two branches
BY, BH = 192, 74
f.line(HX[0], CY + CH, HX[0], BY, color=T.neu, sw=2)
for x in HX[1:]:
    f.line(x, CY + CH, x, BY, color=T.neu, sw=2)
box(HX[0], BY, 260, BH, 'Representativity', 'Neyman (1934)')
box(630, BY, 600, BH, 'Ecological validity', 'Schmuckler (2001)')

# under the branches
LY = 312
f.text(HX[0], LY, 'who is in the sample', size='tick', anchor='mid')
f.text(HX[0], LY + 28, 'vs. the target population', size='tick', anchor='mid')
for x, name, gloss in zip(HX[1:], ['setting', 'stimulus', 'response'],
                          ['where it happens', 'what is delivered', 'what is measured']):
    f.line(x, BY + BH, x, LY - 26, color=T.neu, sw=2)
    f.text(x, LY, name, size='label', weight='emph', anchor='mid')
    f.text(x, LY + 28, gloss, size='tick', color=T.mut, anchor='mid')

# where each branch is studied
f.text(HX[0], 410, '→ Ch2', size='label', weight='emph', anchor='mid')
f.line(340, 384, 920, 384, color=T.rule, sw=1.5)
f.text(630, 410, '→ Ch3, Ch4', size='label', weight='emph', anchor='mid')

f.save('s01-what-external-validity-means-here')
