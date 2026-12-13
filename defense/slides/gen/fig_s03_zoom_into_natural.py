"""Slide 3 · Zoom into "natural" (card o3z · A · Ladder, then zoom into "natural"). Three-step build:
  -a  the ladder as a strip of four rungs
  -b  both malaria designs pinned on Natural
  -c  Natural opens into a two-column box: feed experiment vs campaign evaluation, rows WHO, WHAT and AWARE
      (in both, respondents never knew they were in an experiment).
Slide 15 (fig_s15_two_designs_back_to_the_ladder.py) imports build('c') so the two stay identical.

Colour: WHO row only. Blue (T.tgt) = we choose who is treated; orange (T.chp) = the platform chooses.
Numbers, all from thesis 02-malaria/body.tex: feed experiment Mar–Apr 2021, two weeks, ~90% of the list
reached, 4.9 ads per person (l. 42, 532); campaign evaluation: 39 of 79 districts treated (l. 159),
3.6 impressions per reached user (l. 110, 593), live ~5 months in the study states (Aug 19 2020 – Jan 6 2021,
l. 190), engagement-optimized (l. 18), recall +3 p.p. (l. 39)."""

from house import Fig, T

RX = [120, 360, 600, 840]  # rung centres
SY = 52  # strip baseline
BOX = (12, 118, 948, None)  # x0, y0, x1 of the opened box; its bottom follows the rows (rows())
HEADS = (BOX[0] + 120, BOX[0] + 538)  # left edge of the two column heads


def strip(f, hi=3):
    """The four-rung ladder; rung `hi` (0 Lab .. 3 Natural; None for none) is drawn large and in ink.
    Also used by fig_s37b_zoom_into_framed.py (hi=2)."""
    f.arrow(RX[0] - 60, SY, RX[3] + 80, SY, color=T.neu, sw=2)
    for i, (x, lab) in enumerate(zip(RX, ["Lab", "Artefactual", "Framed", "Natural"])):
        nat = i == hi
        f.text(
            x,
            SY - 20,
            lab,
            size="label" if nat else "tick",
            weight="emph" if nat else "normal",
            color=T.ink if nat else T.mut,
            anchor="mid",
        )
        f.circle(x, SY, 11 if nat else 7, fill=T.ink if nat else T.neu)


def pins(f):
    # both designs hang off Natural, landing where their column heads sit once the box opens
    x0, y0 = BOX[0], BOX[1]
    for hx, lab in ((HEADS[0], "Feed experiment"), (HEADS[1], "Campaign evaluation")):
        f.line(RX[3], SY + 11, hx + 100, y0 + 12, color=T.neu, sw=2)
        f.text(hx, y0 + 40, lab, size="label", weight="emph")


GAP, PAD = 12, 8  # between rows; below the last row


def ch(lines):
    """Cell height for a title plus `lines` lines of text."""
    return 48 + 24 * len(lines)


def cell(f, x, y, w, h, title, lines, fill, tcol):
    f.rect(x, y, w, h, fill=fill, rx=6)
    f.text(x + 16, y + 30, title, size="label", weight="emph", color=tcol)
    for i, s in enumerate(lines):
        f.text(x + 16, y + 56 + i * 24, s, size="tick", color=T.ink)


def box(f):
    x0, y0, x1 = BOX[:3]
    hx, c1, c2, cw = x0 + 14, x0 + 104, x0 + 104 + 418, 404
    # rows: (label, (title, lines, fill, title colour) for each column)
    # WHO is the colour row (blue = we choose, orange = platform chooses); the rest are neutral
    who = ["Those reached by our recruitment campaigns"]
    aware = "Unaware of the experimental manipulation"
    rows = [
        ("WHO", (("Survey Respondents", who, T.tgt_tint, T.tgt_dark),
                 ("Survey Respondents", who, T.chp_tint, T.chp_dark))),
        ("WHAT", (("Our short, directly-targeted, high-intensity campaign",
                   ["~90% reached, 4.9 impressions each", "Over two weeks"], T.neu_tint, T.ink),
                  ("The nation-wide campaign", ["3.6 impressions each", "Over ~5 months"], T.neu_tint, T.ink))),
        ("AWARE", ((aware, ["Ads come from MNM's page; our survey never mentions them"], T.neu_tint, T.ink),
                   (aware, ["Treatment assigned by district, invisible to residents"], T.neu_tint, T.ink))),
    ]
    heights = [max(ch(c[1]) for c in cells) for _, cells in rows]
    y1 = y0 + 56 + sum(heights) + GAP * (len(rows) - 1) + PAD
    # zoom wedge from the Natural node to the box
    f.path(
        f"M{RX[3] - 11},{SY} L{x0},{y0} L{x1},{y0} L{RX[3] + 11},{SY} Z",
        fill=T.neu_tint,
        extra='fill-opacity="0.45"',
    )
    f.rect(x0, y0, x1 - x0, y1 - y0, fill=T.bg, stroke=T.ink, sw=2, rx=8)
    # column heads
    f.text(HEADS[0], y0 + 40, "Feed experiment", size="label", weight="emph")
    f.text(HEADS[1], y0 + 40, "Campaign evaluation", size="label", weight="emph")
    y = y0 + 56
    for (lab, cells), h in zip(rows, heights):
        f.text(hx, y + 30, lab, size="tick", weight="emph", color=T.mut)
        for cx, (title, lines, fill, tcol) in zip((c1, c2), cells):
            cell(f, cx, y, cw, h, title, lines, fill, tcol)
        y += h + GAP


def build(step):
    f = Fig(grid=1.2)
    if step == "c":
        box(f)
    strip(f, None if step == "a" else 3)
    if step == "b":
        pins(f)
    return f


if __name__ == "__main__":
    for s in "abc":
        build(s).save(f"s03-zoom-into-natural-{s}")
