"""Slide 2 · The Harrison–List ladder (card o3 · A · The ladder as cumulative dimensions).
Conceptual diagram, no data. Source: Harrison & List (2004, p. 1014) via thesis 00-introduction.tex
(Harrison–List paragraph). Each rung = the previous one plus one thing. Row wording is the decided defense
terminology (README §4): intentional subject pool / natural context (partial at framed, full at natural) /
subjects unaware. Cells are ink (no platform/target meaning, so neither orange nor blue)."""

from house import Fig, T

f = Fig(grid=1.2)
COLS = ["Lab", "Artefactual", "Framed", "Natural"]
ROWS = [
    ("intentional subject pool", "chosen for the question", [0, 2, 2, 2]),
    ("field context", "partial: real task · full: real setting", [0, 0, 1, 2]),
    (
        "natural context and subjects unaware",
        "natural environment, unaware of the experiment",
        [0, 0, 0, 2],
    ),
]
EX = [
    ("students,", "abstract task"),
    ("survey ad", "(prior lit.)"),
    ("Ch4", "Bebbo"),
    ("Ch3", "both designs"),
]

X0, CW, CELLW = 420, 132, 112  # first column centre, column pitch, cell width
Y0, RP, CELLH = 52, 82, 60  # first row top, row pitch, cell height
cx = [X0 + i * CW for i in range(4)]

for x, c in zip(cx, COLS):
    f.text(
        x,
        32,
        c,
        size="tick",
        weight="emph" if c == "Natural" else "normal",
        anchor="mid",
    )

for r, (lab, gloss, cells) in enumerate(ROWS):
    y = Y0 + r * RP
    f.text(10, y + 27, lab, size="label", weight="emph")
    f.text(10, y + 54, gloss, size="tick", color=T.mut)
    for x, v in zip(cx, cells):
        x0 = x - CELLW / 2
        f.rect(x0, y, CELLW, CELLH, fill=T.neu_tint, rx=4)
        if v:
            f.rect(x0, y, CELLW * (v / 2), CELLH, fill=T.ink, rx=4)
            if v == 1:  # partial: square off the cut edge
                f.rect(x0 + CELLW / 2 - 6, y, 6, CELLH, fill=T.ink)

# direction of travel
AY = Y0 + 3 * RP + 4
f.arrow(cx[0] - CELLW / 2, AY, cx[3] + CELLW / 2 + 6, AY, color=T.mut, sw=2)
f.text(
    cx[0] - CELLW / 2 - 12,
    AY + 7,
    "more realism",
    size="tick",
    color=T.mut,
    anchor="end",
)
for x, (a, b) in zip(cx, EX):
    em = a.startswith("Ch")
    f.text(
        x,
        AY + 32,
        a,
        size="tick",
        weight="emph" if em else "normal",
        color=T.ink if em else T.mut,
        anchor="mid",
    )
    f.text(
        x,
        AY + 56,
        b,
        size="tick",
        weight="emph" if em else "normal",
        color=T.ink if em else T.mut,
        anchor="mid",
    )

# what the taxonomy does not grade
f.line(10, 392, 950, 392, color=T.rule, sw=1.5)

f.save("s02-the-harrison-list-ladder")
