"""Slide 3 · Zoom into "natural" (card o3z · A · Ladder, then zoom into "natural"). Three-step build:
  -a  the ladder as a strip of four rungs
  -b  both malaria designs pinned on Natural
  -c  Natural opens into a two-column box: feed experiment vs campaign evaluation, rows WHO and WHAT.
Slide 15 (fig_s15_two_designs_back_to_the_ladder.py) imports build('c') so the two stay identical.

Colour: WHO row only. Blue (T.tgt) = we choose who is treated; orange (T.chp) = the platform chooses.
Numbers, all from thesis 02-malaria/body.tex: feed experiment Mar–Apr 2021, two weeks, ~90% of the list
reached, 4.9 ads per person (l. 42, 532); campaign evaluation: 39 of 79 districts treated (l. 159),
3.6 impressions per reached user (l. 110, 593), live ~5 months in the study states (Aug 19 2020 – Jan 6 2021,
l. 190), engagement-optimized (l. 18), recall +3 p.p. (l. 39)."""
from house import Fig, T

RX = [120, 360, 600, 840]                  # rung centres
SY = 52                                    # strip baseline
BOX = (12, 118, 948, 452)                  # x0, y0, x1, y1 of the opened box
HEADS = (BOX[0] + 120, BOX[0] + 538)       # left edge of the two column heads


def strip(f, step):
    f.arrow(RX[0] - 60, SY, RX[3] + 80, SY, color=T.neu, sw=2)
    for i, (x, lab) in enumerate(zip(RX, ['Lab', 'Artefactual', 'Framed', 'Natural'])):
        nat = i == 3 and step != 'a'
        f.text(x, SY - 20, lab, size='label' if nat else 'tick', weight='emph' if nat else 'normal',
               color=T.ink if nat else T.mut, anchor='mid')
        f.circle(x, SY, 11 if nat else 7, fill=T.ink if nat else T.neu)


def pins(f):
    # both designs hang off Natural, landing where their column heads sit once the box opens
    x0, y0 = BOX[0], BOX[1]
    for hx, lab in ((HEADS[0], 'Feed experiment'), (HEADS[1], 'Campaign evaluation')):
        f.line(RX[3], SY + 11, hx + 100, y0 + 12, color=T.neu, sw=2)
        f.text(hx, y0 + 40, lab, size='label', weight='emph')


def cell(f, x, y, w, h, title, lines, fill, tcol):
    f.rect(x, y, w, h, fill=fill, rx=6)
    f.text(x + 16, y + 36, title, size='label', weight='emph', color=tcol)
    for i, s in enumerate(lines):
        f.text(x + 16, y + 68 + i * 28, s, size='tick', color=T.ink)


def box(f):
    x0, y0, x1, y1 = BOX
    # zoom wedge from the Natural node to the box
    f.path(f'M{RX[3] - 11},{SY} L{x0},{y0} L{x1},{y0} L{RX[3] + 11},{SY} Z', fill=T.neu_tint,
           extra='fill-opacity="0.45"')
    f.rect(x0, y0, x1 - x0, y1 - y0, fill=T.bg, stroke=T.ink, sw=2, rx=8)
    hx, c1, c2, cw = x0 + 14, x0 + 104, x0 + 104 + 418, 404
    # column heads
    f.text(HEADS[0], y0 + 40, 'Feed experiment', size='label', weight='emph')
    f.text(HEADS[1], y0 + 40, 'Campaign evaluation', size='label', weight='emph')
    # WHO: the colour row (blue = we choose, orange = platform chooses)
    wy, wh = y0 + 58, 128
    f.text(hx, wy + 36, 'WHO', size='tick', weight='emph', color=T.mut)
    cell(f, c1, wy, cw, wh, 'handpicked', ['our respondents, randomized', 'we choose who is treated'],
         T.tgt_tint, T.tgt_dark)
    cell(f, c2, wy, cw, wh, 'delivered by the engine', ['whoever Meta serves in 39 districts',
                                                       'the platform chooses'], T.chp_tint, T.chp_dark)
    # WHAT: neutral
    qy, qh = wy + wh + 12, 128
    f.text(hx, qy + 36, 'WHAT', size='tick', weight='emph', color=T.mut)
    cell(f, c1, qy, cw, qh, 'saturated', ['~90% reached, 4.9 ads each', 'two weeks, Mar–Apr 2021'],
         T.neu_tint, T.ink)
    cell(f, c2, qy, cw, qh, 'the campaign as run', ['3.6 impressions per reached user',
                                                   '~5 months, engagement-optimized'], T.neu_tint, T.ink)


def build(step):
    f = Fig(grid=1.2)
    if step == 'c':
        box(f)
    strip(f, step)
    if step == 'b':
        pins(f)
    return f


if __name__ == '__main__':
    for s in 'abc':
        build(s).save(f's03-zoom-into-natural-{s}')
