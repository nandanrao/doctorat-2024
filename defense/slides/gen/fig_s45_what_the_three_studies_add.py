"""Slide 45 · What the three studies add (card s1 · D · The tree, filled in).
The opening O2 tree (slide 1) cut to three branches, each with its chapter, one claim and its evidence.
Wording from viz-brainstorm/gen/bookend.py (S1-D, locked). Numbers: Ch2 70 of 72 cells within ±25% of the
cost-aware optimum (viz-brainstorm/gen/f4opt.py, US production data); Ch3 +7.7 p.p. bednet use for low-SES
in the feed experiment (02-malaria/body.tex l. 560); Ch4 2.8% = 29 of 1,020 used Bebbo on more than 3 days
(slide 39; 03-bebbo/body.tex "less than 3%")."""

import house
from house import Fig, T


def wrap(s, px, width, face="Regular"):
    return house.wrap(
        s,
        px,
        width,
        weight={"Regular": 400, "Medium": 500}[face] if isinstance(face, str) else face,
    )


COLS = [
    (
        190,
        "Representativity",
        "who is in the sample",
        "Ch2",
        "A new methodology for recruiting online.",
        "With intentional optimization for representativity, well-defined. ",
    ),
    (
        576,
        "Ecological validity",
        "Natural Field Experiments for Ad Campaigns",
        "Ch3",
        "The Feed Experiment as a new method for evaluating ad campaigns",
        "Identifies mechanisms that the cluster-randomized campaign evaluation cannot, also significantly cheaper",
    ),
    (
        962,
        "Ecological validity",
        "Framed Experiment for Apps as Intervention",
        "Ch4",
        "Low takeup in apps is an inherent challenge for evaluations & RCTs",
        "Apps for behavioral change must have well-defined populations, unusually high takeup, or incentivized usage",
    ),
]
CW = 370
MID = 576
CLAIM, EV = 25, 20  # rendered px: claim and evidence text
PAD = 6

f = Fig()
f.rect(MID - 170, 2, 340, 52, fill=T.bg, stroke=T.ink, sw=2.5, rx=8)
f.text(MID, 36, "External validity", size="head", weight="emph", anchor="mid")
HY, HH = 76, 80
for cx, name, gloss, ch, claim, ev in COLS:
    x = cx - CW / 2 + PAD
    f.polyline([(MID, 54), (MID, 65), (cx, 65), (cx, HY)], color=T.neu, sw=2)
    f.rect(cx - CW / 2, HY, CW, HH, fill=T.neu_tint, rx=8)
    f.text(cx, HY + 33, name, size="head", weight="emph", anchor="mid")
    f.text(cx, HY + 62, gloss, size="label", color=T.mut, anchor="mid")
    f.text(x, HY + HH + 42, ch, size="label", weight="emph", color=T.mut)
    y = HY + HH + 84
    for ln in wrap(claim, CLAIM, CW - 2 * PAD, "Medium"):
        f.text(x, y, ln, size=CLAIM, weight="emph")
        y += 35
    y += 18
    for ln in wrap(ev.strip(), EV, CW - 2 * PAD):
        f.text(x, y, ln, size=EV, color=T.mut)
        y += 30
    assert y - 30 <= 540, (ch, y)
f.save("s45-what-the-three-studies-add")
